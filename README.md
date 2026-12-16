# VoiceMate AI — Business Receptionist & Order Tracking

A real-time phone receptionist built with Twilio Conversation Relay, OpenAI, FastAPI and SQLAlchemy. It can answer callers, look up purchase orders, create support tickets, keep call transcripts, and optionally transfer calls to a human.

## Features

- Inbound Twilio Voice calls through `<Connect><ConversationRelay>`.
- Twilio handles speech recognition and text-to-speech; the backend handles business logic and LLM reasoning.
- OpenAI tool calling for PO lookup, ticket creation and human-handoff requests.
- SQLite demo database (PostgreSQL supported through `DATABASE_URL`).
- Demo seed orders: `PO-1001`, `PO-1002`, `PO-1003`.
- REST endpoints for orders, tickets, calls and health.
- Optional transfer to a configured staff number.
- Twilio signature validation for HTTP webhooks and WebSocket handshakes.

## Built With

This project is built with the following technologies:

- **[Twilio Conversation Relay](https://www.twilio.com/en-us/voice/conversational-ai)** — Powers real-time inbound voice calls, speech recognition (STT), and text-to-speech (TTS) with WebSocket streaming for conversational AI.
- **[Twilio Voice APIs](https://www.twilio.com/en-us/voice/api)** — Handles incoming calls, TwiML response generation, and optional call transfer to human agents via the Calls API.
- **[OpenAI API](https://openai.com/api/)** — GPT-3.5-turbo with function calling for natural language understanding, business logic reasoning, and tool execution (order lookup, ticket creation, transfer requests).
- **[FastAPI](https://fastapi.tiangolo.com/)** — High-performance Python web framework for REST endpoints and WebSocket handler.
- **[SQLAlchemy 2.0](https://www.sqlalchemy.org/)** — ORM for database operations and schema management.
- **[PostgreSQL](https://www.postgresql.org/)** — Production database (Railway managed service) for persistent storage of orders, tickets, and call logs.
- **[Uvicorn](https://www.uvicorn.org/)** — ASGI application server for running FastAPI with WebSocket support.
- **[Railway](https://railway.app/)** — Platform-as-a-Service for deploying the FastAPI backend and PostgreSQL database.
- **[Python 3.11+](https://www.python.org/)** — Runtime environment.

### Technology Stack Summary

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Voice Input/Output | Twilio Conversation Relay (WebSocket) | Real-time speech recognition and synthesis |
| Inbound Calls | Twilio Voice API | Call handling and routing |
| AI Agent | OpenAI GPT-3.5-turbo | Natural language understanding and decision-making |
| Backend | FastAPI + Uvicorn | REST API and WebSocket handler |
| Database | PostgreSQL (Railway) | Persistent data storage |
| ORM | SQLAlchemy 2.0 | Database abstraction layer |
| Deployment | Railway | Cloud hosting (backend + database) |

## Architecture

Caller → Twilio Voice / Conversation Relay → FastAPI WebSocket → OpenAI tool-calling loop → SQLAlchemy database → spoken response.

## Run locally

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Set `OPENAI_API_KEY`. For local-only API testing, set `VERIFY_TWILIO_SIGNATURES=false`. Start the app:

```bash
uvicorn app.main:app --reload --port 8000
```

Open `http://localhost:8000/health` and `http://localhost:8000/docs`.

The database is created automatically. Example orders are seeded on first startup.

## Deploy to Render

1. Push this project to a public GitHub repository.
2. In Render, choose **New → Blueprint** and select the repository (or create a Docker web service).
3. Set the environment variables listed in `.env.example`.
4. Set `PUBLIC_BASE_URL` to the exact deployed HTTPS origin, e.g. `https://voicemate-ai.onrender.com`.
5. Use a managed PostgreSQL database for production and set `DATABASE_URL` to its connection string.
6. Deploy and confirm `/health` returns `{"status":"ok","service":"VoiceMate AI"}`.

Do not commit `.env` or secrets.

## Twilio setup

1. Create/verify a Twilio account and obtain a Voice-capable phone number. Availability and regulatory requirements vary by country.
2. Enable the required Conversation Relay / AI-ML feature addendum in the Twilio Console if prompted.
3. Deploy the app first so it has a public HTTPS/WSS endpoint.
4. In the Twilio Console, configure the phone number's **A call comes in** webhook:
   - URL: `https://YOUR_HOST/voice`
   - Method: `POST`
5. Set `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER` and `PUBLIC_BASE_URL`.
6. Set `TRANSFER_TO_NUMBER` to a staff phone number in E.164 format if human handoff is required.
7. Call the Twilio number and try: “Can you check PO-1001?” or “I need to raise a support ticket.”

The app generates TwiML that connects the call to `wss://YOUR_HOST/ws`. Twilio must be able to reach the WSS endpoint.

## Demo scenarios

- **PO status:** “Please check purchase order PO-1001.” Expected demo response: Dispatched, expected delivery 18 December 2026.
- **Create a ticket:** “I need support. The access point is not connecting.” VoiceMate asks for the customer name and ticket details, then returns a ticket ID.
- **Human support:** “I want to speak to a person.” If `TRANSFER_TO_NUMBER` is configured, the app attempts to bridge the call.

## API endpoints

- `GET /health`
- `GET /api/orders`
- `POST /api/orders`
- `GET /api/tickets`
- `GET /api/calls`

Example order creation:

```bash
curl -X POST https://YOUR_HOST/api/orders \
  -H 'Content-Type: application/json' \
  -d '{"po_number":"PO-2001","customer_name":"Example Ltd","item":"Router","quantity":2,"status":"Processing","expected_delivery":"2026-12-28"}'
```

## Security and production notes

- Keep all API keys and Twilio credentials in deployment secrets, never source control.
- Keep Twilio signature validation enabled in production.
- Use PostgreSQL, TLS, backups, rate limits and authenticated admin endpoints before exposing business data publicly. The demo `/api/*` endpoints are intentionally simple and should be protected before production use.
- Add customer identity verification and access-control rules before returning sensitive order details. This sample asks for PO numbers but does not implement a full customer identity check.
- Do not use this starter to collect payment-card data, passwords, OTPs or other sensitive authentication secrets.
- Confirm the caller-disclosure, consent, call recording and data-retention requirements applicable to your jurisdiction before production use.
- The sample stores call transcripts. Add a retention policy and redact personal information before using real customer calls.
- The included handoff uses the Twilio Calls API to replace the active call's TwiML. Test this behavior with your Twilio number and staff phone before a public demo.

## Hackathon submission checklist

- [ ] Public GitHub repository with MIT license.
- [ ] Deployed HTTPS app and WSS endpoint.
- [ ] Working Twilio phone number and test call.
- [ ] Demo order and ticket scenario recorded.
- [ ] Public YouTube demo under 3 minutes.
- [ ] Public hosted trigger/test link and safe test instructions.
- [ ] Architecture description and deployment instructions.
- [ ] Remove secrets and personal caller data from repository and video.

## License

MIT.
