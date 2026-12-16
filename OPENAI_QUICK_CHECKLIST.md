# 🔑 OpenAI API Key - Quick Checklist

## ✅ Before You Start
- [ ] You have a Railway account
- [ ] Your VoiceMate AI app is deployed on Railway
- [ ] You have an OpenAI account (or can create one)
- [ ] You have credit/payment method on OpenAI

---

## 🚀 PHASE 1: Get OpenAI API Key (2 minutes)

### Visit OpenAI
```
Go to: https://platform.openai.com/api/keys
```

### Steps:
1. [ ] Login with your OpenAI account
2. [ ] Click: **+ Create new secret key**
3. [ ] Name it: `VoiceMate AI`
4. [ ] Click: **Create secret key**
5. [ ] **COPY** the entire key
   - It starts with: `sk-`
   - Full length: ~48 characters
6. [ ] **Paste it somewhere safe** (you'll only see it once!)

### Result:
- [ ] You have your API key saved

---

## 🚂 PHASE 2: Add to Railway (2 minutes)

### Visit Railway
```
Go to: https://railway.app
```

### Steps:
1. [ ] Login with your Railway account
2. [ ] Click: Your **VoiceMate AI** project
3. [ ] You should see:
   - [ ] FastAPI app
   - [ ] PostgreSQL database
4. [ ] Click: The **FastAPI app** (NOT the database!)
5. [ ] At the top, click: **Variables** tab
6. [ ] Click: **+ Add Variable**
7. [ ] Fill in:
   ```
   Variable Name:  OPENAI_API_KEY
   Variable Value: sk-... (paste your key)
   ```
8. [ ] Click: **Add** or **Save**
9. [ ] The page should show your new variable
   - [ ] Can see: `OPENAI_API_KEY = sk-...` (hidden)
10. [ ] Wait 30 seconds for the app to redeploy

### Result:
- [ ] Railway redeploys automatically
- [ ] You see the variable in the list

---

## ✅ PHASE 3: Verify It Works (1 minute)

### Check Health Endpoint
```
Visit: https://voicemate-ai-production.up.railway.app/health
```

**You should see:**
```json
{
  "status": "ok",
  "service": "VoiceMate AI"
}
```

- [ ] Health check shows "ok"

### Check Demo Orders
```
Visit: https://voicemate-ai-production.up.railway.app/api/orders
```

**You should see:**
```json
[
  {
    "po_number": "PO-1001",
    "customer_name": "Acme Technologies",
    "item": "Network switches",
    ...
  },
  ...
]
```

- [ ] 3 demo orders are visible

### Result:
- [ ] ✅ OpenAI API Key is successfully configured!
- [ ] ✅ Ready to make test calls

---

## 🧪 PHASE 4: Configure Twilio Webhook (3 minutes)

### Visit Twilio Console
```
Go to: https://console.twilio.com
```

### Steps:
1. [ ] Login with your Twilio account
2. [ ] Click: **Phone Numbers** (left menu)
3. [ ] Click: **Manage Numbers**
4. [ ] Click: **Your Twilio phone number**
5. [ ] Find: **Voice** section
6. [ ] Under "A call comes in", set:
   ```
   https://voicemate-ai-production.up.railway.app/voice
   ```
7. [ ] Click: **Save**

### Result:
- [ ] Webhook URL is configured
- [ ] Ready to receive calls

---

## 📱 PHASE 5: Make Your First Test Call (5 minutes)

### Call Your Twilio Number
1. [ ] From your phone, dial your Twilio number
2. [ ] Listen to the greeting from VoiceMate AI
3. [ ] Say one of these:
   - [ ] "What's the status of order PO-1001?"
   - [ ] "Tell me about my delivery"
   - [ ] "Check on my order"
4. [ ] Listen for the AI response
   - You should hear: "Network switches order for Acme Technologies, currently dispatched, expected delivery 2026-12-18"
5. [ ] The call ends

### Result:
- [ ] ✅ You hear the AI respond!
- [ ] ✅ System is working end-to-end!

---

## 📊 PHASE 6: Review the Call Transcript (1 minute)

### Visit Call Logs
```
Go to: https://voicemate-ai-production.up.railway.app/api/calls
```

**You should see your call:**
```json
[
  {
    "call_sid": "...",
    "caller_number": "+1...",
    "transcript": "What's the status of order PO-1001?",
    "summary": "Customer asked about order status...",
    "created_at": "2026-12-16T16:34:56..."
  }
]
```

### Items to check:
- [ ] Caller number matches your phone
- [ ] Transcript shows what you said
- [ ] Summary shows AI understood the question
- [ ] Timestamp is recent

### Result:
- [ ] ✅ Full call history is being saved!

---

## 🎉 YOU'RE DONE!

### ✅ All Phases Complete:
- [ ] PHASE 1 ✅ Got OpenAI API Key
- [ ] PHASE 2 ✅ Added to Railway
- [ ] PHASE 3 ✅ Verified it works
- [ ] PHASE 4 ✅ Configured Twilio
- [ ] PHASE 5 ✅ Made test call
- [ ] PHASE 6 ✅ Reviewed transcript

### Your system is now:
- ✅ **LIVE & FULLY OPERATIONAL**
- ✅ **Ready for production calls**
- ✅ **Recording call transcripts**
- ✅ **Powered by AI**

---

## 🆘 If Something Goes Wrong

### "Invalid API Key" error
```
[ ] Verify the key starts with "sk-"
[ ] Check there are no extra spaces
[ ] Try regenerating a new key on OpenAI
```

### Call doesn't connect
```
[ ] Wait 2 minutes (redeploy might be happening)
[ ] Check /health endpoint responds
[ ] Verify Twilio webhook URL is correct
```

### No transcript appears
```
[ ] Wait 30 seconds
[ ] Try making another call
[ ] Check /api/calls endpoint
```

### AI doesn't respond
```
[ ] Check you have credit in OpenAI account
[ ] Verify OPENAI_API_KEY variable is set in Railway
[ ] Try redeploying from Railway dashboard
```

---

## 📚 Documentation

- **Full Guide:** [OPENAI_SETUP.md](./OPENAI_SETUP.md)
- **Main Docs:** [START_HERE.md](./START_HERE.md)
- **Deployment:** [RAILWAY_DEPLOYMENT.md](./RAILWAY_DEPLOYMENT.md)

---

## ⏱️ Time Summary

| Phase | Time | Total |
|-------|------|-------|
| Get API Key | 2 min | 2 min |
| Add to Railway | 2 min | 4 min |
| Verify Setup | 1 min | 5 min |
| Configure Twilio | 3 min | 8 min |
| Test Call | 5 min | 13 min |
| Review Transcript | 1 min | 14 min |

**Total: ~15 minutes to full production! ✅**

---

**Your VoiceMate AI is ready. Let's make some calls! 🚀**
