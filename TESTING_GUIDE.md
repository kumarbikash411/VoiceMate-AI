# VoiceMate AI - Testing Guide
## Railway + PostgreSQL + Twilio Integration

---

## 📋 Testing Overview

This guide walks you through testing **VoiceMate AI** deployment with:
- **FastAPI Backend** on Railway
- **PostgreSQL Database** on Railway  
- **Twilio Voice/Conversation Relay** for inbound calls
- **OpenAI Integration** for AI reasoning

---

## ✅ Phase 1: Local Development Testing

### 1.1 Prerequisites
```bash
# Check Python version (3.11+)
python --version

# Check if pip and virtualenv are available
python -m venv --help
```

### 1.2 Setup Local Environment
```bash
cd /Users/bikashkumar/VoiceMate\ AI/voicemate-ai

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your credentials
# - OPENAI_API_KEY (required for AI)
# - TWILIO_ACCOUNT_SID
# - TWILIO_AUTH_TOKEN
# - TWILIO_PHONE_NUMBER
# - TRANSFER_TO_NUMBER (optional, for human handoff)
# - Set VERIFY_TWILIO_SIGNATURES=false for local testing
```

### 1.3 Start Local Server
```bash
uvicorn app.main:app --reload --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

---

## 🧪 Phase 2: API Testing (Without Twilio)

### 2.1 Health Check
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "ok",
  "service": "VoiceMate AI"
}
```

### 2.2 List Demo Orders
```bash
curl http://localhost:8000/api/orders
```

**Expected Response:**
```json
[
  {
    "po_number": "PO-1001",
    "customer_name": "Acme Technologies",
    "item": "Network switches",
    "quantity": 5,
    "status": "Dispatched",
    "expected_delivery": "2026-12-18",
    "tracking_reference": "DEMO-TRK-1001"
  },
  ...
]
```

### 2.3 Create New Order
```bash
curl -X POST http://localhost:8000/api/orders \
  -H 'Content-Type: application/json' \
  -d '{
    "po_number": "PO-2001",
    "customer_name": "Test Company Ltd",
    "item": "Router 5G",
    "quantity": 2,
    "status": "Processing",
    "expected_delivery": "2026-12-28"
  }'
```

**Expected Response:**
```json
{
  "created": true,
  "po_number": "PO-2001"
}
```

### 2.4 List Support Tickets
```bash
curl http://localhost:8000/api/tickets
```

**Expected Response:**
```json
[]
```

### 2.5 List Call Logs
```bash
curl http://localhost:8000/api/calls
```

**Expected Response:**
```json
[]
```

---

## 🌐 Phase 3: Twilio Voice Setup (Webhook Testing)

### 3.1 Create ngrok/LocalTunnel for Local HTTPS

If you're testing locally, expose your app to the internet:

**Option A: Using ngrok**
```bash
ngrok http 8000
```

**Option B: Using LocalTunnel**
```bash
npx localtunnel --port 8000
```

**Example Output:**
```
Your Tunnel URL is: https://something-unique.ngrok.io
```

### 3.2 Update Local `.env` for Tunnel Testing
```bash
PUBLIC_BASE_URL=https://something-unique.ngrok.io
VERIFY_TWILIO_SIGNATURES=false  # Temporarily for testing
```

### 3.3 Configure Twilio Phone Number Webhook
1. Log in to [Twilio Console](https://console.twilio.com)
2. Navigate to **Phone Numbers** → Select your voice-enabled number
3. Set **A call comes in** to:
   - **URL:** `https://your-tunnel.ngrok.io/voice`
   - **Method:** `POST`
4. Click **Save**

### 3.4 Test Voice Webhook
```bash
# Simulate Twilio's initial POST to /voice
curl -X POST http://localhost:8000/voice \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'CallSid=CA1234567890abcdef&From=%2B919876543210&To=%2B1xxxxxxxxxx&CallStatus=ringing'
```

**Expected Response:** TwiML XML connecting to WebSocket
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Connect>
    <ConversationRelay url="wss://your-tunnel.ngrok.io/ws" .../>
  </Connect>
</Response>
```

---

## 📞 Phase 4: Simulated Call Testing (WebSocket)

### 4.1 Test WebSocket Connection with Mock Call

Create a test script: `test_ws.py`

```python
import asyncio
import websockets
import json

async def test_websocket():
    async with websockets.connect("ws://localhost:8000/ws") as ws:
        # Send setup event (simulating Twilio Conversation Relay)
        setup = {
            "type": "setup",
            "callSid": "CA1234567890abcdef",
            "from": "+919876543210"
        }
        await ws.send(json.dumps(setup))
        print(f"Sent: {setup}")
        
        # Receive greeting
        resp = await ws.recv()
        print(f"Received: {resp}")
        
        # Simulate user asking about PO
        prompt = {
            "type": "prompt",
            "voicePrompt": "Can you check purchase order PO-1001?",
            "last": True
        }
        await ws.send(json.dumps(prompt))
        print(f"Sent: {prompt}")
        
        # Receive response
        resp = await ws.recv()
        print(f"Received: {resp}")

asyncio.run(test_websocket())
```

**Run:**
```bash
pip install websockets
python test_ws.py
```

---

## ☁️ Phase 5: Railway Deployment Testing

### 5.1 Prepare for Railway

**Create GitHub Repository:**
```bash
cd /Users/bikashkumar/VoiceMate\ AI/voicemate-ai
git init
git add .
git commit -m "Initial VoiceMate AI commit"
git remote add origin https://github.com/YOUR_USERNAME/voicemate-ai.git
git push -u origin main
```

### 5.2 Deploy on Railway

1. Go to [Railway.app](https://railway.app)
2. Click **New** → **GitHub Repo**
3. Select your repository
4. Railway will auto-detect FastAPI
5. Set environment variables in Railway dashboard:
   - `OPENAI_API_KEY`
   - `TWILIO_ACCOUNT_SID`
   - `TWILIO_AUTH_TOKEN`
   - `TWILIO_PHONE_NUMBER`
   - `TRANSFER_TO_NUMBER`
   - `PUBLIC_BASE_URL=https://your-railway-app.railway.app`
   - `VERIFY_TWILIO_SIGNATURES=true`
6. Click **Deploy**

### 5.3 Add PostgreSQL Database to Railway

1. In Railway project, click **+ Add**
2. Select **PostgreSQL**
3. Railway auto-injects `DATABASE_URL` environment variable
4. Redeploy the app

### 5.4 Test Railway Deployment

```bash
# Replace YOUR_RAILWAY_APP with your actual Railway URL
RAILWAY_URL="https://your-railway-app.railway.app"

# Test health endpoint
curl $RAILWAY_URL/health

# List orders
curl $RAILWAY_URL/api/orders

# View API docs
open $RAILWAY_URL/docs
```

### 5.5 Configure Twilio Webhook to Railway

1. Update Twilio phone number webhook:
   - **URL:** `https://your-railway-app.railway.app/voice`
   - **Method:** `POST`

---

## 🎤 Phase 6: Live Call Testing

### 6.1 Dial Your Twilio Number

Call your Twilio voice number and test these scenarios:

#### Scenario 1: Check Purchase Order
**What to say:**
> "Can you check purchase order PO-1001?"

**Expected behavior:**
- VoiceMate asks for clarification
- VoiceMate retrieves order details
- VoiceMate reads: "Network switches, 5 units, dispatched, expected delivery December 18, 2026"

#### Scenario 2: Create Support Ticket
**What to say:**
> "I need to create a support ticket. The access point is not connecting to the network."

**Expected behavior:**
- VoiceMate asks for customer name
- VoiceMate asks for issue description
- VoiceMate creates ticket (e.g., VM-00001)
- Ticket appears in `/api/tickets`

#### Scenario 3: Request Human Transfer
**What to say:**
> "I want to speak to a real person."

**Expected behavior:**
- VoiceMate says: "One moment, let me connect you to our team."
- Call transfers to `TRANSFER_TO_NUMBER`
- If not configured, VoiceMate says: "I'm unable to connect you to someone right now"

#### Scenario 4: Multiple Interactions
**What to say:**
1. "What's my order status?"
2. "My PO number is PO-1002."
3. "When will it arrive?"

**Expected behavior:**
- VoiceMate handles multi-turn conversation
- Uses OpenAI tools to retrieve data
- Provides accurate responses

### 6.2 Verify Call Log

After your call, check the call logs:

```bash
curl https://your-railway-app.railway.app/api/calls
```

**Expected Response:**
```json
[
  {
    "call_sid": "CA1234567890abcdef",
    "caller_number": "+919876543210",
    "transcript": "Caller: Can you check purchase order PO-1001?\nVoiceMate: ...",
    "summary": "",
    "created_at": "2026-12-16T14:30:00"
  }
]
```

---

## 🔍 Phase 7: PostgreSQL Data Verification

### 7.1 Access Railway PostgreSQL

```bash
# In Railway dashboard:
# 1. Click PostgreSQL plugin
# 2. Copy the CONNECTION_STRING
# 3. Use psql or any PostgreSQL client

psql "postgresql://username:password@host:port/railway"
```

### 7.2 Query Tables

```sql
-- Check orders
SELECT * FROM orders;

-- Check support tickets
SELECT * FROM support_tickets;

-- Check call logs
SELECT * FROM call_logs;

-- Count records
SELECT COUNT(*) FROM orders;
SELECT COUNT(*) FROM support_tickets;
SELECT COUNT(*) FROM call_logs;
```

---

## 🐛 Phase 8: Troubleshooting

| Issue | Diagnosis | Solution |
|-------|-----------|----------|
| `OPENAI_API_KEY missing` | AI features disabled | Add OpenAI key to `.env` or Railway secrets |
| `Twilio signature invalid` | Webhook signature mismatch | Set `VERIFY_TWILIO_SIGNATURES=false` for local, or verify tunnel URL |
| `WebSocket connection refused` | Server not running or wrong URL | Ensure `PUBLIC_BASE_URL` matches tunnel/deployment URL |
| `Order not found` | Database not seeded | Restart app to trigger `seed_demo_data()` |
| `Transfer failed` | Missing Twilio credentials | Verify `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TRANSFER_TO_NUMBER` |
| `Call not logged` | Database write issue | Check PostgreSQL connection, check `DATABASE_URL` |
| `502 Bad Gateway on Railway` | App crashed | Check Railway logs, verify all env vars set |

---

## ✨ Phase 9: Validation Checklist

- [ ] **Local**: Health check passes (`/health`)
- [ ] **Local**: Demo orders listed (`/api/orders`)
- [ ] **Local**: Can create new order (`POST /api/orders`)
- [ ] **Local**: WebSocket accepts connections
- [ ] **Tunnel**: Voice webhook returns valid TwiML
- [ ] **Railway**: App deployed and healthy
- [ ] **Railway**: PostgreSQL database connected
- [ ] **Railway**: Environment variables all set
- [ ] **Twilio**: Phone number webhook configured
- [ ] **Live Call**: Can ask about PO and hear response
- [ ] **Live Call**: Can create support ticket
- [ ] **Live Call**: Call transcript saved to database
- [ ] **Live Call**: Human transfer works (if configured)

---

## 📊 Performance Testing

### Load Test (Advanced)
```bash
# Using Apache Bench
ab -n 100 -c 10 https://your-railway-app.railway.app/health

# Using wrk (if installed)
wrk -t4 -c100 -d10s https://your-railway-app.railway.app/health
```

### Database Query Performance
```sql
-- Measure query performance
EXPLAIN ANALYZE SELECT * FROM orders WHERE po_number = 'PO-1001';
```

---

## 📝 Logging & Monitoring

### View Railway Logs
```bash
# In Railway dashboard:
# Click on your app → View Logs → Real-time logs
```

### Local Logging
```python
# Already configured in app/main.py
# Logs appear in console output
logging.basicConfig(level=logging.INFO)
```

---

## 🎯 Next Steps

1. **Complete all phases** in order
2. **Document any failures** with error messages
3. **Record a demo call** showing all features
4. **Create YouTube demo** (under 3 minutes)
5. **Share test report** with deployment link

---

## 📞 Support Scenarios Reference

### Demo PO Numbers (Pre-seeded)
- **PO-1001**: Acme Technologies - Network switches (Dispatched, Dec 18, 2026)
- **PO-1002**: Bluebird Systems - Fiber patch cords (Processing, Dec 22, 2026)
- **PO-1003**: Mistral Solutions - Wireless APs (Ready for dispatch, Dec 19, 2026)

### Demo Test Cases
1. **Happy Path**: Caller asks about PO → VoiceMate provides status
2. **Error Handling**: Caller asks about non-existent PO → VoiceMate asks for clarification
3. **Ticket Creation**: Caller describes issue → VoiceMate creates ticket
4. **Human Handoff**: Caller says "speak to a person" → Transfer initiated
5. **Multi-turn**: Caller asks multiple questions → Conversation continues

---

**Last Updated:** 2026-12-16  
**Status:** Ready for Testing  
**Version:** 1.0.0
