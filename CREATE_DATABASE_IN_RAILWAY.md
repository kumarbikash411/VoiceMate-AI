# 🗄️ How to Create PostgreSQL Database in Railway - Step by Step

**Goal:** Create a PostgreSQL database on Railway for VoiceMate AI

---

## 📋 Prerequisites

Before starting, make sure you have:
- [ ] Railway account (https://railway.app)
- [ ] VoiceMate AI project pushed to GitHub
- [ ] Railway project already created for your FastAPI app

---

## 🚀 Step-by-Step Guide to Create Database

### Step 1: Go to Your Railway Project

1. Open https://railway.app in your browser
2. Log in to your account
3. Click on your **VoiceMate AI project**

---

### Step 2: Add PostgreSQL to Your Project

1. Inside your Railway project, look for the **+ Add** button (usually in top right or center of screen)
2. Click **+ Add**
3. You'll see options:
   - New Service
   - Existing Service
   - **GitHub Repo** (skip this)

---

### Step 3: Select PostgreSQL from Options

1. After clicking **+ Add**, you'll see a list of available databases
2. Look for **PostgreSQL** in the list
3. Click on **PostgreSQL**

**What you should see:**
```
MySQL
PostgreSQL  ← Click this
MongoDB
Redis
...
```

---

### Step 4: PostgreSQL Will Auto-Create

Railway will automatically:
- Create a PostgreSQL instance
- Generate a random password
- Assign a hostname
- Set the port to 5432
- Create a default database named `railway`

**You should see:**
```
PostgreSQL
Status: Starting...
(Wait 30-60 seconds for it to be "Running")
```

---

### Step 5: Wait for PostgreSQL to Be Ready

Railway will show the status:
```
Creating...  → Starting...  → Running... ✅
```

**Wait until it says "Running"** (usually takes 30-60 seconds)

---

### Step 6: Get Your Database Connection Details

Once PostgreSQL shows "Running":

1. Click on the **PostgreSQL** box/card
2. Click on the **Data** tab (or **Settings**)
3. You should see:

```
Host:        xxxx.railway.internal
Port:        5432
Database:    railway
Username:    postgres
Password:    (auto-generated)
```

---

### Step 7: Copy the Connection String

1. Look for **CONNECTION_STRING** or **DATABASE_URL**
2. It will look like:
```
postgresql://postgres:password@host:5432/railway
```

3. Click **Copy** button next to it

---

### Step 8: Verify Your FastAPI App Gets the Connection

Railway automatically injects the `DATABASE_URL` environment variable!

**How to verify:**

1. Click on your **FastAPI app** (the other service in your project)
2. Click **Variables** tab
3. Look for `DATABASE_URL` - it should be there! ✅

If it's NOT there:
1. Add it manually
2. Paste the connection string you copied
3. Click Save

---

## ✅ Your Database is Now Created!

After completing the steps above:

```
✅ PostgreSQL database created
✅ Running on Railway
✅ DATABASE_URL set in your app environment
✅ Ready for FastAPI connection
```

---

## 🔍 How to Verify It's Working

### Method 1: Check in Railway Dashboard

1. PostgreSQL service shows "Running" ✅
2. You can see Host, Port, Username info ✅
3. DATABASE_URL is set in your app variables ✅

### Method 2: Test Connection (Optional)

Once your FastAPI app is deployed:

```bash
curl https://your-railway-app.railway.app/api/orders
```

Expected response: Array of demo orders (if working!)

---

## 📊 Database Details After Creation

```
Type:           PostgreSQL 15+
Cloud:          Railway (auto-managed)
Database Name:  railway
Username:       postgres
Port:           5432
Backups:        Automatic (daily)
SSL/TLS:        Automatic
Pricing:        Included in Railway plan
```

---

## 🎯 What Happens Next

After PostgreSQL is created on Railway:

1. **FastAPI app connects** to PostgreSQL automatically via DATABASE_URL
2. **Tables are created** (orders, support_tickets, call_logs)
3. **Demo data is seeded** (3 purchase orders)
4. **Your app is ready** to accept calls!

---

## 🐛 Troubleshooting

### "I don't see PostgreSQL option"

**Solution:**
1. Make sure you're in the right project
2. Click **+ Add** again
3. If still not visible, scroll down in the services list

### "PostgreSQL is stuck on 'Creating...'"

**Solution:**
1. Wait 60 seconds (sometimes takes longer)
2. If still stuck, reload the page (F5)
3. If not working, delete it and try again

### "DATABASE_URL not showing in my app variables"

**Solution:**
1. Redeploy your FastAPI app
2. Railway will auto-inject the variable
3. Check again after redeploy

### "Connection refused error when app starts"

**Solution:**
1. Make sure PostgreSQL is fully "Running" first
2. Wait 30 seconds after it shows "Running"
3. Then redeploy your FastAPI app

---

## 📝 Screenshots Guide

If you're unsure where to click:

```
Railway Dashboard
├─ Your Project
│  ├─ FastAPI App (service 1)
│  ├─ + Add button (click here!) ← STEP 2
│  └─ PostgreSQL (service 2) ← APPEARS AFTER STEP 3
│     ├─ Status: Running ✅
│     ├─ Data tab (click here) ← STEP 6
│     └─ Shows connection info
│
└─ Your FastAPI App
   └─ Variables tab
      └─ DATABASE_URL (auto-set) ✅
```

---

## ✨ Success Indicators

Your database is successfully created when:

1. ✅ PostgreSQL shows "Running" in Railway dashboard
2. ✅ DATABASE_URL appears in your app's Variables
3. ✅ You can see Host, Port, Username details
4. ✅ Your FastAPI app deploys without connection errors
5. ✅ `/api/orders` endpoint returns demo data

---

## 🚀 Next Steps After Database Creation

1. **Deploy your FastAPI app** (if not done)
   - Push to GitHub
   - Railway will auto-deploy

2. **Verify connection** 
   - Visit `/health` endpoint
   - Visit `/api/orders` endpoint

3. **Configure Twilio**
   - Set webhook URL to your Railway app

4. **Make test call**
   - Call your Twilio number
   - Say "Check PO-1001"

---

## 📞 Still Need Help?

If database creation fails:

1. Try refreshing Railway page (F5)
2. Try deleting and creating again
3. Check Railway status: https://railway.app/status
4. See documentation: RAILWAY_DEPLOYMENT.md

---

**Version:** 1.0.0  
**Date:** December 16, 2026  
**Status:** Database creation guide complete
