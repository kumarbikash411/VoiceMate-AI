# VoiceMate AI - Railway Deployment Guide

**Quick Reference for Production Deployment**

---

## 🚀 5-Minute Railway Setup

### Step 1: Prepare Repository
```bash
cd voicemate-ai

# Initialize Git (if not already)
git init
git add .
git commit -m "VoiceMate AI - Ready for production"
git remote add origin https://github.com/YOUR_USERNAME/voicemate-ai.git
git push -u origin main
```

### Step 2: Create Railway Project
1. Go to [railway.app](https://railway.app)
2. Click **Create New Project** → **GitHub**
3. Select `voicemate-ai` repository
4. Railway auto-detects FastAPI

### Step 3: Add PostgreSQL Database
1. In Railway project → Click **+ Add**
2. Select **PostgreSQL**
3. Railway auto-injects `DATABASE_URL` environment variable
4. Click **Deploy**

### Step 4: Set Environment Variables
In Railway dashboard → Variables:

```
PUBLIC_BASE_URL=https://your-railway-app-name.railway.app
ENVIRONMENT=production
BUSINESS_NAME=VoiceMate AI

OPENAI_API_KEY=sk-YOUR_ACTUAL_KEY_HERE
OPENAI_MODEL=gpt-4o-mini

TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_actual_token
TWILIO_PHONE_NUMBER=+1xxxxxxxxxx
TRANSFER_TO_NUMBER=+91xxxxxxxxxx

VERIFY_TWILIO_SIGNATURES=true
```

**Note:** Railway automatically provides `DATABASE_URL`

### Step 5: Configure Twilio Webhook
1. Log in to [Twilio Console](https://console.twilio.com)
2. Go to **Phone Numbers** → Select your voice number
3. Set **A call comes in** to:
   - **URL:** `https://your-railway-app-name.railway.app/voice`
   - **Method:** `POST`
4. Click **Save**

### Step 6: Test Deployment
```bash
# From command line or browser
curl https://your-railway-app-name.railway.app/health

# Expected response:
# {"status":"ok","service":"VoiceMate AI"}
```

### Step 7: Make a Test Call
1. Call your Twilio phone number
2. Say: "Can you check purchase order PO-1001?"
3. VoiceMate responds with order details
4. Check logs: `https://your-railway-app-name.railway.app/api/calls`

---

## 🔑 Getting Your Credentials

### OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Click **Create new secret key**
3. Copy the key (starts with `sk-`)
4. ⚠️ **Never commit this to Git**

### Twilio Credentials
1. Log in to [Twilio Console](https://console.twilio.com)
2. Find **Account SID** and **Auth Token** on dashboard
3. Go to **Phone Numbers** → Find your number
4. Copy **Phone Number** (E.164 format: `+1...`)
5. ⚠️ **Never commit these to Git**

---

## 📊 Railway Dashboard Monitoring

### View Logs
- **Main Tab:** View real-time application logs
- **Deployments:** See deployment history
- **Environment:** Manage variables

### Common Issues

| Problem | Solution |
|---------|----------|
| **502 Bad Gateway** | Check logs, verify all env vars set |
| **WebSocket Connection Refused** | Verify `PUBLIC_BASE_URL` matches your Railway domain |
| **OpenAI errors** | Verify `OPENAI_API_KEY` is valid |
| **Call not connecting** | Verify Twilio webhook URL in console |

---

## 🗄️ PostgreSQL Database Access

### From Railway Dashboard
1. Click **PostgreSQL** plugin
2. Copy **CONNECTION_STRING**
3. Use with your favorite PostgreSQL client:

```bash
psql "postgresql://user:password@host:port/railway"
```

### Useful Queries
```sql
-- Check tables
SELECT * FROM information_schema.tables WHERE table_schema='public';

-- Count records
SELECT COUNT(*) FROM orders;
SELECT COUNT(*) FROM support_tickets;
SELECT COUNT(*) FROM call_logs;

-- View recent calls
SELECT call_sid, caller_number, created_at FROM call_logs ORDER BY created_at DESC LIMIT 10;
```

---

## 🔐 Production Security Checklist

Before going live, ensure:

- [ ] `VERIFY_TWILIO_SIGNATURES=true` in production
- [ ] All credentials in Railway Variables (not in code)
- [ ] PostgreSQL database connected (not SQLite)
- [ ] HTTPS enforced (automatic with Railway)
- [ ] Rate limiting configured (optional, add middleware)
- [ ] API endpoints protected (optional, add auth)
- [ ] Backups enabled (Railway PostgreSQL backups)
- [ ] Error logging configured
- [ ] Call transcripts retention policy set

---

## 🚨 Troubleshooting

### App Won't Deploy
```bash
# Check logs in Railway dashboard
# Common causes:
# 1. Missing environment variables
# 2. Python version incompatibility (need 3.11+)
# 3. Invalid requirements.txt
```

### WebSocket Connection Fails
- Verify `PUBLIC_BASE_URL` is correct (no trailing slash)
- Check Twilio webhook URL matches
- Look for "WebSocket" errors in logs

### OpenAI API Errors
- Verify API key format: `sk-...`
- Check account has credits
- Verify model name: `gpt-4o-mini`

### Twilio Call Issues
- Verify phone number is active
- Check Twilio webhook configuration
- Ensure webhook returns valid TwiML

---

## 📈 Scaling

As your usage grows:

1. **PostgreSQL:** Railway auto-scales
2. **FastAPI:** Click **Railway Settings** → Increase replicas
3. **Monitor:** Use Railway analytics for load patterns

---

## 📞 Support Contacts

- **Twilio Support:** https://support.twilio.com
- **OpenAI Support:** https://help.openai.com
- **Railway Support:** https://railway.app/support

---

## 🎯 Next Steps

1. ✅ Deploy to Railway (this guide)
2. 📞 Configure Twilio webhook
3. 🧪 Make test calls
4. 🔐 Enable production security features
5. 📊 Monitor logs and metrics
6. 🚀 Go live!

---

**Status:** Ready for Production  
**Version:** 1.0.0
