import json
import logging
from urllib.parse import urlparse
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.responses import Response, JSONResponse
from sqlalchemy.orm import Session
from twilio.request_validator import RequestValidator
from twilio.twiml.voice_response import VoiceResponse
from .config import settings
from .db import init_db, SessionLocal
from .models import Order, SupportTicket, CallLog
from .services import generate_reply, transfer_call, save_call_log

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("voicemate")
app = FastAPI(title=settings.app_name, version="1.0.0")

@app.on_event("startup")
def startup():
    init_db()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def verify_signature(request: Request, form_values: dict | None = None):
    if not settings.verify_twilio_signatures:
        return True
    if not settings.twilio_auth_token:
        raise HTTPException(status_code=503, detail="Twilio signature verification is enabled but TWILIO_AUTH_TOKEN is missing.")
    signature = request.headers.get("X-Twilio-Signature", "")
    validator = RequestValidator(settings.twilio_auth_token)
    url = str(request.url)
    if settings.public_base_url.startswith("https://YOUR-"):
        raise HTTPException(status_code=503, detail="Set PUBLIC_BASE_URL to your deployed HTTPS URL.")
    # Use the externally visible URL behind a reverse proxy.
    parsed = urlparse(settings.public_base_url)
    external_url = f"{parsed.scheme}://{parsed.netloc}{request.url.path}"
    if request.url.query:
        external_url += f"?{request.url.query}"
    return validator.validate(external_url, form_values or {}, signature)

@app.get("/")
def home():
    return {"service": settings.app_name, "status": "running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}

@app.post("/voice")
async def voice(request: Request):
    form = dict(await request.form())
    if not verify_signature(request, form):
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")
    response = VoiceResponse()
    connect = response.connect(action=f"{settings.public_base_url.rstrip('/')}/connect-action")
    relay = connect.conversation_relay(
        url=f"{settings.public_base_url.replace('https://', 'wss://').rstrip('/')}/ws",
        welcome_greeting=f"Hello, thank you for calling {settings.business_name}. I'm VoiceMate, your virtual receptionist. How can I help you today?",
        language="en-IN",
        interruptible="true",
        dtmf_detection="true",
        hints="purchase order, PO number, invoice, quotation, delivery, dispatch, warranty, Inter Nexus"
    )
    return Response(content=str(response), media_type="application/xml")

@app.post("/connect-action")
async def connect_action(request: Request):
    form = dict(await request.form())
    if not verify_signature(request, form):
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")
    # Conversation Relay has ended. End gracefully unless a separate fallback is configured.
    response = VoiceResponse()
    response.say("Thank you for calling. Goodbye.")
    response.hangup()
    return Response(content=str(response), media_type="application/xml")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    # Twilio signs the initial WebSocket handshake. The ASGI request URL must
    # match the public wss URL translated to https for RequestValidator.
    if settings.verify_twilio_signatures:
        signature = websocket.headers.get("x-twilio-signature", "")
        if not settings.twilio_auth_token or not signature:
            await websocket.close(code=1008)
            return
        validator = RequestValidator(settings.twilio_auth_token)
        public_ws = settings.public_base_url.replace("https://", "wss://").rstrip("/") + "/ws"
        public_https = public_ws.replace("wss://", "https://")
        if not validator.validate(public_https, {}, signature):
            await websocket.close(code=1008)
            return

    await websocket.accept()
    db = SessionLocal()
    messages = []
    transcript = []
    call_sid = ""
    caller = "unknown"
    try:
        while True:
            raw = await websocket.receive_text()
            event = json.loads(raw)
            event_type = event.get("type")
            if event_type == "setup":
                call_sid = event.get("callSid", "")
                caller = event.get("from", "unknown")
                log.info("Conversation started call=%s caller=%s", call_sid, caller)
            elif event_type == "prompt":
                if not event.get("last", True):
                    continue
                caller_text = (event.get("voicePrompt") or "").strip()
                if not caller_text:
                    continue
                transcript.append(f"Caller: {caller_text}")
                messages.append({"role": "user", "content": caller_text})
                answer = generate_reply(db, messages, caller)
                messages.append({"role": "assistant", "content": answer})
                transcript.append(f"VoiceMate: {answer}")
                await websocket.send_text(json.dumps({
                    "type": "text", "token": answer, "last": True,
                    "interruptible": True
                }))
                if any(x in caller_text.lower() for x in ["human", "real person", "representative", "speak to someone", "talk to a person"]):
                    if settings.transfer_to_number:
                        # Transfer only when the assistant has told the caller it is attempting handoff.
                        if transfer_call(call_sid):
                            log.info("Transfer initiated call=%s", call_sid)
            elif event_type == "dtmf":
                digit = event.get("digit", "")
                if digit == "0":
                    transfer_call(call_sid)
            elif event_type == "interrupt":
                log.info("Caller interrupted call=%s", call_sid)
            elif event_type == "error":
                log.warning("Twilio relay error: %s", event.get("description"))
    except WebSocketDisconnect:
        log.info("Conversation ended call=%s", call_sid)
    except Exception:
        log.exception("WebSocket error call=%s", call_sid)
    finally:
        try:
            save_call_log(db, call_sid, caller, "\n".join(transcript))
        except Exception:
            log.exception("Could not save call log")
        db.close()

@app.get("/api/orders")
def list_orders(db: Session = Depends(get_db)):
    rows = db.query(Order).order_by(Order.id.desc()).all()
    return [{"po_number": x.po_number, "customer_name": x.customer_name, "item": x.item,
             "quantity": x.quantity, "status": x.status, "expected_delivery": x.expected_delivery,
             "tracking_reference": x.tracking_reference} for x in rows]

@app.post("/api/orders")
def add_order(payload: dict, db: Session = Depends(get_db)):
    required = ["po_number", "customer_name", "item", "quantity", "status"]
    if any(k not in payload for k in required):
        raise HTTPException(status_code=400, detail=f"Required fields: {', '.join(required)}")
    row = Order(**{k: payload[k] for k in required},
                expected_delivery=payload.get("expected_delivery", ""),
                tracking_reference=payload.get("tracking_reference", ""))
    db.add(row)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=409, detail="PO number already exists")
    return {"created": True, "po_number": row.po_number}

@app.get("/api/tickets")
def list_tickets(db: Session = Depends(get_db)):
    rows = db.query(SupportTicket).order_by(SupportTicket.id.desc()).all()
    return [{"ticket_number": x.ticket_number, "customer_name": x.customer_name,
             "category": x.category, "description": x.description, "status": x.status,
             "created_at": x.created_at.isoformat()} for x in rows]

@app.get("/api/calls")
def list_calls(db: Session = Depends(get_db)):
    rows = db.query(CallLog).order_by(CallLog.id.desc()).limit(100).all()
    return [{"call_sid": x.call_sid, "caller_number": x.caller_number,
             "transcript": x.transcript, "summary": x.summary,
             "created_at": x.created_at.isoformat()} for x in rows]
