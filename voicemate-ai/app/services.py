import json
import logging
import re
from sqlalchemy.orm import Session
from openai import OpenAI
from twilio.rest import Client
from .config import settings
from .models import Order, SupportTicket, CallLog

log = logging.getLogger(__name__)
client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

SYSTEM_PROMPT = """You are VoiceMate, a professional, friendly business receptionist.
You answer calls for {business}. Keep spoken answers concise, natural and clear.
You can look up purchase orders and create support tickets using tools.
Never invent order status, delivery dates, ticket numbers, prices or commitments.
Ask for a PO/order number when missing. Confirm key details before creating a ticket.
Do not disclose another customer's information. If a caller cannot be verified by a PO
number and customer name, only share the minimum order status needed for the inquiry.
If the request is urgent, sensitive, disputed, or outside your tools, offer human help.
Do not collect payment card details, passwords, OTPs or other secrets.
The caller is speaking by phone; avoid markdown, long lists and visual formatting.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_order",
            "description": "Look up a purchase order by exact PO number.",
            "parameters": {
                "type": "object",
                "properties": {"po_number": {"type": "string"}},
                "required": ["po_number"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_support_ticket",
            "description": "Create a support ticket after the caller has described the issue.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {"type": "string"},
                    "category": {"type": "string"},
                    "description": {"type": "string"}
                },
                "required": ["customer_name", "category", "description"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "request_human_handoff",
            "description": "Request a transfer to a human team member when caller asks for a person or the issue needs human review.",
            "parameters": {
                "type": "object",
                "properties": {"reason": {"type": "string"}},
                "required": ["reason"],
                "additionalProperties": False
            }
        }
    }
]

def lookup_order(db: Session, po_number: str):
    clean = re.sub(r"[^A-Za-z0-9-]", "", po_number).upper()
    order = db.query(Order).filter(Order.po_number == clean).first()
    if not order:
        return {"found": False, "message": "No order was found for that PO number. Please check the number."}
    return {
        "found": True, "po_number": order.po_number, "customer_name": order.customer_name,
        "item": order.item, "quantity": order.quantity, "status": order.status,
        "expected_delivery": order.expected_delivery or "Not available",
        "tracking_reference": order.tracking_reference or "Not available"
    }

def create_ticket(db: Session, caller_number: str, customer_name: str, category: str, description: str):
    count = db.query(SupportTicket).count() + 1
    ticket_number = f"VM-{count:05d}"
    ticket = SupportTicket(
        ticket_number=ticket_number, caller_number=caller_number or "unknown",
        customer_name=customer_name[:180], category=category[:100],
        description=description[:4000]
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return {"created": True, "ticket_number": ticket.ticket_number, "status": ticket.status}

def execute_tool(db: Session, name: str, args: dict, caller: str):
    if name == "lookup_order":
        return lookup_order(db, args["po_number"])
    if name == "create_support_ticket":
        return create_ticket(db, caller, args["customer_name"], args["category"], args["description"])
    if name == "request_human_handoff":
        return {"handoff_requested": True, "reason": args["reason"]}
    return {"error": "Unsupported tool"}

def generate_reply(db: Session, messages: list, caller: str):
    if client is None:
        return "Thank you for calling. The AI service is not configured yet. Please contact our team directly."
    working = [{"role": "system", "content": SYSTEM_PROMPT.format(business=settings.business_name)}] + messages[-12:]
    try:
        for _ in range(4):
            result = client.chat.completions.create(
                model=settings.openai_model,
                messages=working,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.3,
            )
            message = result.choices[0].message
            if not message.tool_calls:
                return message.content or "I'm sorry, I didn't catch that. Could you please repeat?"
            working.append(message)
            for tool_call in message.tool_calls:
                try:
                    args = json.loads(tool_call.function.arguments or "{}")
                    output = execute_tool(db, tool_call.function.name, args, caller)
                except Exception as exc:
                    log.exception("Tool execution failed")
                    output = {"error": "I couldn't complete that action. Please try again or ask for a team member."}
                working.append({
                    "role": "tool", "tool_call_id": tool_call.id,
                    "content": json.dumps(output, ensure_ascii=False)
                })
        return "I can help with that. Could you please tell me a little more?"
    except Exception:
        log.exception("OpenAI request failed")
        return "I'm sorry, I'm having trouble accessing the assistant right now. Would you like me to arrange a call back?"

def transfer_call(call_sid: str):
    if not (settings.twilio_account_sid and settings.twilio_auth_token and settings.transfer_to_number and call_sid):
        return False
    try:
        twilio = Client(settings.twilio_account_sid, settings.twilio_auth_token)
        twiml = f'<Response><Say>One moment while I connect you to our team.</Say><Dial>{settings.transfer_to_number}</Dial></Response>'
        twilio.calls(call_sid).update(twiml=twiml)
        return True
    except Exception:
        log.exception("Call transfer failed")
        return False

def save_call_log(db: Session, call_sid: str, caller: str, transcript: str, summary: str = ""):
    if not call_sid:
        return
    row = db.query(CallLog).filter(CallLog.call_sid == call_sid).first()
    if row:
        row.transcript = transcript[-20000:]
        row.summary = summary[:2000]
    else:
        db.add(CallLog(call_sid=call_sid, caller_number=caller or "unknown",
                       transcript=transcript[-20000:], summary=summary[:2000]))
    db.commit()
