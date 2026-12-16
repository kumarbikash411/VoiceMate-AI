# 🔑 Add OpenAI API Key to Railway

## Quick Overview

Your VoiceMate AI system is **100% ready** but needs one thing:
- **OpenAI API Key** - So the AI can answer customer questions

Without it: ❌ System can't understand questions
With it: ✅ AI-powered customer support working!

---

## 🚀 3-Step Setup (5 minutes)

### Step 1️⃣ Get OpenAI API Key (2 minutes)

Go to: **https://platform.openai.com/api/keys**

1. Login with your OpenAI account
2. Click: **+ Create new secret key**
3. Name it: `VoiceMate AI`
4. Click: **Create secret key**
5. **COPY** the key (you'll only see it once!)

> **Don't have OpenAI?** Sign up at https://openai.com (need credit card)

---

### Step 2️⃣ Add to Railway Variables (2 minutes)

Go to: **https://railway.app**

1. Login with your Railway account
2. Click: Your **VoiceMate AI** project
3. Click: The **FastAPI app** (NOT the database!)
4. Click: **Variables** tab
5. Click: **+ Add Variable**

**Add this:**
```
Variable Name:  OPENAI_API_KEY
Variable Value: sk-... (paste your key here)
```

6. Click: **Save**
7. Wait: ~30 seconds for auto-redeploy ⏳

---

### Step 3️⃣ Verify It Works (1 minute)

After redeploy, check:

**URL:** https://voicemate-ai-production.up.railway.app/health

Should see:
```json
{"status":"ok","service":"VoiceMate AI"}
```

**URL:** https://voicemate-ai-production.up.railway.app/api/orders

Should see: 3 demo orders ✅

---

## 🧪 Test Your Setup

Once OpenAI API Key is added:

### Configure Twilio Webhook
1. Go to: https://console.twilio.com
2. Phone Numbers → Manage Numbers
3. Select your number
4. Set Voice webhook to:
   ```
   https://voicemate-ai-production.up.railway.app/voice
   ```
5. Save

### Make a Test Call
1. Call your Twilio number
2. Say: **"What's the status of order PO-1001?"**
3. Hear: **"Network switches order for Acme Technologies, currently dispatched, expected delivery 2026-12-18"**

### View the Transcript
Check: **https://voicemate-ai-production.up.railway.app/api/calls**

You'll see:
- Caller number
- Full transcript
- AI response
- Timestamp

---

## 🎯 What Gets Configured

### Environment Variables Needed

| Variable | Value | Purpose |
|----------|-------|---------|
| `OPENAI_API_KEY` | `sk-...` | ✅ **Required** - For AI responses |
| `DATABASE_URL` | Auto | Already set by Railway |
| `PORT` | `8000` | Already set |

### Optional Variables

| Variable | Example | Purpose |
|----------|---------|---------|
| `OPENAI_MODEL` | `gpt-4-mini` | Which AI model (optional) |
| `ENVIRONMENT` | `production` | App environment |
| `TWILIO_AUTH_TOKEN` | `your-token` | Twilio auth |
| `TWILIO_ACCOUNT_SID` | `your-sid` | Twilio account |

---

## 📋 Checklist

Before making real calls:

- [ ] Got OpenAI API Key from platform.openai.com
- [ ] Added `OPENAI_API_KEY` to Railway Variables
- [ ] Waited 30 seconds for redeploy
- [ ] Verified health check passes
- [ ] Verified /api/orders shows 3 demo orders
- [ ] Configured Twilio webhook URL
- [ ] Made test phone call
- [ ] Heard AI response about order
- [ ] Checked /api/calls for transcript

**All checked?** ✅ You're live!

---

## ⚠️ Troubleshooting

### "Invalid API key" error
- [ ] Check key starts with `sk-`
- [ ] Check no extra spaces in key
- [ ] Try regenerating key on OpenAI website
- [ ] Verify variable name is exactly `OPENAI_API_KEY`

### App keeps redeploying
- [ ] That's normal! Railway redeploys with new variables
- [ ] Wait 2-3 minutes to stabilize
- [ ] Check "Deployments" tab for status

### AI doesn't respond
- [ ] Make sure OpenAI API key is set
- [ ] Check you have credit in OpenAI account
- [ ] Try calling again (sometimes takes 5-10 seconds)

### API key not found
- [ ] Make sure it's added to FastAPI app, NOT database
- [ ] Try redeploying manually from Railway dashboard

---

## 💡 System Flow

```
Customer calls Twilio number
           ↓
VoiceMate AI answers
           ↓
Customer says: "What's order PO-1001?"
           ↓
Twilio sends audio to: /voice endpoint
           ↓
OpenAI processes using your API key ⭐
           ↓
Database queried for order details
           ↓
AI generates response: "Network switches, dispatched..."
           ↓
Response sent back to caller
           ↓
Call transcript saved to database
```

---

## 🎉 Success!

Once OpenAI API Key is set up:

✅ AI understands customer questions
✅ Database is automatically queried
✅ Natural responses generated
✅ Call transcripts saved
✅ You can review calls anytime

**Your AI customer support is LIVE!** 🚀

---

## 📚 More Help

- **Railway Dashboard:** https://railway.app
- **OpenAI API Keys:** https://platform.openai.com/api/keys
- **Twilio Console:** https://console.twilio.com
- **Your App URL:** https://voicemate-ai-production.up.railway.app

---

**Questions?** Check the main documentation in this repository!
