# 🗄️ Railway PostgreSQL Database Setup & Verification

**Status:** PostgreSQL database created on Railway ✅

---

## 🔍 Step 1: Verify Database Connection

### In Railway Dashboard:

1. Go to your Railway project
2. Click on **PostgreSQL** plugin
3. You should see:
   - ✅ Status: "Running"
   - ✅ Database name: `railway`
   - ✅ Username: `postgres`
   - ✅ Password: (auto-generated)
   - ✅ Host: (railway domain)
   - ✅ Port: 5432

### Check Environment Variables:

In your FastAPI app's Variables section, you should see:
```
DATABASE_URL=postgresql://postgres:password@host:port/railway
```

Railway automatically injects this! ✅

---

## 🚀 Step 2: Deploy Your FastAPI App

### If Not Yet Deployed:

1. Push code to GitHub (if not done)
   ```bash
   git add .
   git commit -m "VoiceMate AI with Railway"
   git push origin main
   ```

2. In Railway Dashboard:
   - Click **+ Add**
   - Select **GitHub Repo**
   - Choose your `voicemate-ai` repository
   - Railway auto-detects FastAPI
   - Click **Deploy**

### Environment Variables Needed:

Railway will show your app + PostgreSQL. Set these variables:

```
PUBLIC_BASE_URL=https://your-railway-app.railway.app
ENVIRONMENT=production
BUSINESS_NAME=VoiceMate AI

OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

TWILIO_ACCOUNT_SID=AC...
TWILIO_AUTH_TOKEN=...
TWILIO_PHONE_NUMBER=+1...
TRANSFER_TO_NUMBER=+91...

VERIFY_TWILIO_SIGNATURES=true

# DATABASE_URL is auto-injected by Railway ✅
```

---

## ✅ Step 3: Verify Deployment is Working

### Check Health Endpoint:

```bash
curl https://your-railway-app.railway.app/health
```

**Expected Response:**
```json
{"status":"ok","service":"VoiceMate AI"}
```

### Check Database Connection:

```bash
curl https://your-railway-app.railway.app/api/orders
```

**Expected Response:** List of demo orders (should have created data in PostgreSQL)
```json
[
  {"po_number":"PO-1001",...},
  {"po_number":"PO-1002",...},
  {"po_number":"PO-1003",...}
]
```

If this works, **your database is connected!** ✅

### View API Docs:

Open in browser:
```
https://your-railway-app.railway.app/docs
```

You should see interactive Swagger documentation.

---

## 🔗 Step 4: Test Database Directly (Optional)

### Access PostgreSQL Console:

1. In Railway Dashboard, click **PostgreSQL**
2. Click **Data** tab → **Connect**
3. Copy the connection string
4. Use psql:

```bash
psql "postgresql://postgres:password@host:5432/railway"
```

### Run These Queries:

```sql
-- Check tables exist
SELECT table_name FROM information_schema.tables 
WHERE table_schema='public';

-- Check demo orders seeded
SELECT COUNT(*) as order_count FROM orders;

-- Check sample order
SELECT * FROM orders WHERE po_number = 'PO-1001';

-- Check other tables
SELECT COUNT(*) FROM support_tickets;
SELECT COUNT(*) FROM call_logs;
```

**Expected Results:**
```
 orders    | 3 rows
 support_tickets | 0 rows
 call_logs | 0 rows
```

---

## 📊 Step 5: Monitor Database in Railway

### View Logs:

Railway → PostgreSQL → **Logs** tab
- Shows all database activity
- Check for connection errors

### View Metrics:

Railway → PostgreSQL → **Metrics** tab
- CPU usage
- Memory usage
- Connection count
- Query performance

---

## 🐛 Troubleshooting

### Database Connection Error

**Error:** `could not connect to server`

**Solutions:**
1. Verify `DATABASE_URL` is set in Variables
2. Check PostgreSQL is "Running" in Railway
3. Wait 2-3 minutes for PostgreSQL to fully initialize
4. Check firewall/IP restrictions (Railway handles this)

### Empty Database (No Demo Orders)

**Error:** No data when querying `/api/orders`

**Solution:**
1. Check app logs for initialization errors
2. Restart your FastAPI app:
   - Railway dashboard → App → **Redeploy**
   - This triggers `seed_demo_data()`

### Tables Not Created

**Error:** `relation "orders" does not exist`

**Solution:**
1. Check app logs: `Looking for "app:main"`
2. The `init_db()` runs on startup
3. Redeploy the app to trigger initialization

### Connection Pool Issues

**Error:** `too many connections`

**Solution:**
1. This rarely happens with Railway's default pool
2. If it occurs, restart your app
3. Check number of active app instances (reduce if > 1)

---

## 🎯 Verification Checklist

- [ ] PostgreSQL shows "Running" in Railway
- [ ] `DATABASE_URL` environment variable set
- [ ] FastAPI app deployed to Railway
- [ ] `/health` endpoint responds
- [ ] `/api/orders` returns demo data
- [ ] `/docs` page loads
- [ ] Can connect via psql (optional)
- [ ] Database contains 3 tables ✅

---

## 📈 What's Next

### Once Database is Verified:

1. **Configure Twilio Webhook**
   - Set webhook URL to your Railway app
   - Method: POST

2. **Make Test Call**
   - Call your Twilio number
   - Say: "Check purchase order PO-1001"
   - Should hear response

3. **Check Call Logs**
   - Visit: `https://your-app.railway.app/api/calls`
   - Should see your call logged in PostgreSQL

---

## 💡 Database Performance Tips

1. **Monitor Connection Pool**
   - Don't create too many instances
   - Use defaults (1-2 replicas)

2. **Backups**
   - Railway auto-backups PostgreSQL
   - Find in Railway → PostgreSQL → Backups

3. **Growth**
   - As you get more calls, database will grow
   - Monitor storage usage
   - PostgreSQL can scale vertically in Railway

---

## 📝 Common Database Queries

### View All Orders
```sql
SELECT * FROM orders ORDER BY id DESC;
```

### View Recent Calls
```sql
SELECT call_sid, caller_number, created_at FROM call_logs 
ORDER BY created_at DESC LIMIT 10;
```

### View Support Tickets
```sql
SELECT * FROM support_tickets ORDER BY created_at DESC;
```

### Check Database Size
```sql
SELECT pg_database.datname, 
       pg_size_pretty(pg_database_size(pg_database.datname)) 
FROM pg_database;
```

---

## 🔐 Security Reminders

✅ **Already Done:**
- PostgreSQL is on Railway (secure cloud)
- Connection uses SSL/TLS by default
- Password is auto-generated and secure

⚠️ **Never:**
- Share DATABASE_URL publicly
- Commit DATABASE_URL to Git
- Use default PostgreSQL password in production

---

## 📞 Still Having Issues?

1. **Check Railway Logs:**
   - Railway Dashboard → Your App → Logs
   - Look for error messages

2. **Check Database Logs:**
   - Railway Dashboard → PostgreSQL → Logs
   - Look for connection errors

3. **Redeploy Your App:**
   - Sometimes fixes initialization issues
   - Forces `init_db()` to run

4. **Review Documentation:**
   - RAILWAY_DEPLOYMENT.md (troubleshooting section)
   - DEPLOYMENT_REPORT.md (security notes)

---

## ✅ Success Indicators

You'll know everything is working when:

✅ Health check returns `{"status":"ok","service":"VoiceMate AI"}`  
✅ `/api/orders` shows 3 demo purchase orders  
✅ `/api/tickets` is empty (ready for calls)  
✅ `/api/calls` is empty (ready to log calls)  
✅ `/docs` shows interactive Swagger UI  
✅ Database has 3 tables with demo data  

---

**You're almost live! 🚀**

Next: Configure Twilio webhook → Make test call → Go live!

---

**Last Updated:** December 16, 2026  
**Version:** 1.0.0
