# ✅ Railway Deployment Verification Checklist

**Status:** PostgreSQL Database Created ✅

---

## 🎯 Immediate Next Steps

### 1. Verify Database Connection (5 minutes)

**In Railway Dashboard:**

```
[ ] PostgreSQL plugin shows "Running" status
[ ] Can see database name, host, port
[ ] DATABASE_URL environment variable visible
```

### 2. Check FastAPI App Deployment (5 minutes)

**Visit these URLs:**

```
[ ] https://your-railway-app.railway.app/health
    Expected: {"status":"ok","service":"VoiceMate AI"}

[ ] https://your-railway-app.railway.app/api/orders
    Expected: Array with 3 demo orders (PO-1001, PO-1002, PO-1003)

[ ] https://your-railway-app.railway.app/docs
    Expected: Swagger UI page loads
```

### 3. Test with cURL (Optional but Recommended)

```bash
# Test health
curl https://your-railway-app.railway.app/health

# Test orders (should return demo data)
curl https://your-railway-app.railway.app/api/orders

# Test API documentation availability
curl -s https://your-railway-app.railway.app/docs | grep -c "swagger"
```

---

## 🗄️ Database Verification (Optional)

### Connect to PostgreSQL Directly

**Get Connection String:**
1. Railway Dashboard → PostgreSQL
2. Click "Data" → "Connect"
3. Copy connection string

**Connect via psql:**
```bash
psql "postgresql://user:password@host:5432/railway"
```

**Run Test Queries:**
```sql
-- List all tables
\dt

-- Check orders table
SELECT COUNT(*) FROM orders;
SELECT * FROM orders LIMIT 3;

-- Check other tables exist
SELECT COUNT(*) FROM support_tickets;
SELECT COUNT(*) FROM call_logs;

-- Exit
\q
```

---

## 🔧 Configuration Status

### Required Variables in Railway

```
✅ DATABASE_URL                (Auto-injected by Railway)
[ ] PUBLIC_BASE_URL            (Set to your app URL)
[ ] OPENAI_API_KEY             (Your OpenAI key)
[ ] TWILIO_ACCOUNT_SID         (From Twilio console)
[ ] TWILIO_AUTH_TOKEN          (From Twilio console)
[ ] TWILIO_PHONE_NUMBER        (Your Twilio number)
[ ] TRANSFER_TO_NUMBER         (For human transfer - optional)
[ ] VERIFY_TWILIO_SIGNATURES   (Set to: true)
```

---

## 📱 Twilio Configuration (Next Step)

### Configure Webhook

```
1. [ ] Log in to twilio.com console
2. [ ] Go to Phone Numbers
3. [ ] Select your voice number
4. [ ] Set "A call comes in" webhook:
       URL: https://your-railway-app.railway.app/voice
       Method: POST
5. [ ] Click Save
```

---

## 🎤 Test Your Deployment

### Make a Test Call

```
1. [ ] Call your Twilio number
2. [ ] Listen for greeting (may take a few seconds to load)
3. [ ] Say: "Can you check purchase order PO-1001?"
4. [ ] Wait for response (may take 5-10 seconds if using real OpenAI key)
5. [ ] Hang up
```

### Check Call Was Logged

```bash
curl https://your-railway-app.railway.app/api/calls
```

Expected: Your call should appear in the list with:
- call_sid
- caller_number
- timestamp
- transcript (if OpenAI key is configured)

---

## 📊 Troubleshooting Guide

### Problem: `/health` returns 502 Bad Gateway

**Cause:** App crashed or not deploying  
**Solution:**
1. Check Railway app logs for errors
2. Verify all required env vars are set
3. Try redeploying: Railway → Your App → Redeploy

### Problem: `/api/orders` returns empty array

**Cause:** Database not initialized  
**Solution:**
1. Wait 30 seconds (first initialization)
2. Redeploy the app to trigger `seed_demo_data()`
3. Check database directly for tables

### Problem: Webhook returns 403 Forbidden

**Cause:** Twilio signature validation failing  
**Solution:**
1. Verify `VERIFY_TWILIO_SIGNATURES=true` is set
2. Verify PUBLIC_BASE_URL matches your app domain
3. Check Twilio webhook URL is exactly correct

### Problem: Call doesn't connect

**Cause:** Multiple possible reasons  
**Solution:**
1. Check railway logs for WebSocket errors
2. Verify `TWILIO_PHONE_NUMBER` is correct
3. Verify Twilio number is voice-enabled
4. Verify webhook method is POST

---

## 🚀 Success Criteria

You're ready to go live when:

```
✅ /health endpoint responds with {"status":"ok",...}
✅ /api/orders shows 3 demo orders from PostgreSQL
✅ /docs page loads with Swagger UI
✅ Twilio webhook URL is configured
✅ Can make inbound call to your Twilio number
✅ Call appears in /api/calls endpoint
✅ No errors in Railway app logs
✅ No errors in Railway PostgreSQL logs
```

---

## 📈 Performance Checklist

```
[ ] Response time < 200ms (from your location)
[ ] No database connection errors in logs
[ ] WebSocket connects without 403 errors
[ ] API calls under 1 second
[ ] Multiple calls don't cause errors
```

---

## 🔐 Security Checklist Before Live

```
[ ] VERIFY_TWILIO_SIGNATURES=true (not false)
[ ] No secrets in Git repository
[ ] DATABASE_URL not exposed publicly
[ ] HTTPS/WSS working (automatic with Railway)
[ ] Twilio signature validation passing
```

---

## 📞 Quick Support Links

| Issue | Link |
|-------|------|
| Railway Logs | Dashboard → Your App → Logs |
| Database Connection | Dashboard → PostgreSQL → Data |
| Environment Vars | Dashboard → Your App → Variables |
| Redeploy | Dashboard → Your App → Redeploy button |
| PostgreSQL Backups | Dashboard → PostgreSQL → Backups |

---

## 🎯 Final Steps

### Today:
1. [ ] Verify database connection
2. [ ] Check all environment variables are set
3. [ ] Test /health and /api/orders
4. [ ] Configure Twilio webhook
5. [ ] Make first test call

### This Week:
1. [ ] Test all demo scenarios (PO lookup, ticket creation, transfer)
2. [ ] Train your team
3. [ ] Monitor logs and performance
4. [ ] Customize demo data with real orders

### Going Live:
1. [ ] All tests passing
2. [ ] Team trained
3. [ ] Monitoring configured
4. [ ] Backups enabled
5. [ ] Launch! 🚀

---

**Status:** PostgreSQL ✅ | FastAPI Ready ⏳ | Testing Needed 📞

**Next:** Verify deployment, configure Twilio, make test call

---

Generated: December 16, 2026  
Version: 1.0.0
