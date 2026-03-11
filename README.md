# KGBV Staff Punch Report — WhatsApp Automation System

Automated daily attendance report system that:
1. Runs a MySQL stored procedure at **5:00 PM IST** every day
2. Formats the result into a clean WhatsApp summary
3. Sends it automatically via the **CallMeBot WhatsApp API**
4. Hosted on **Railway** — runs 24/7 without a local laptop

---

## 📁 Project Structure

```
whapp_report_dse/
├── main.py              # Scheduler entry point
├── db.py                # MySQL connection + stored procedure
├── report.py            # Report formatting
├── whatsapp_sender.py   # CallMeBot WhatsApp API
├── logger.py            # Logging setup
├── requirements.txt     # Python dependencies
├── Procfile             # Railway worker definition
├── railway.toml         # Railway deployment config
├── .env.example         # Environment variable template
└── logs/                # Log files (auto-created)
```

---

## ⚙️ Environment Variables

Copy `.env.example` to `.env` for local testing. On Railway, set these in the **Railway Dashboard → Variables** tab:

| Variable | Description | Example |
|---|---|---|
| `DB_HOST` | MySQL server host/IP | `your-db-host.com` |
| `DB_PORT` | MySQL port | `3306` |
| `DB_USER` | Database username | `root` |
| `DB_PASSWORD` | Database password | `secret123` |
| `DB_NAME` | Database/schema name | `R04` |
| `WHATSAPP_PHONE` | Recipient phone with country code | `+919876543210` |
| `CALLMEBOT_APIKEY` | CallMeBot API key | `123456` |
| `SCHEDULE_TIME` | UTC time to run (HH:MM) | `11:30` (= 5 PM IST) |

---

## 📱 WhatsApp Setup (CallMeBot — One-Time)

> Do this **once** before deploying.

1. **Save** the number `+34 644 71 02 96` in your phone contacts (name it "CallMeBot")
2. **Send a WhatsApp message** to that number:
   ```
   I allow callmebot to send me messages
   ```
3. You will receive a reply with your **API key** (e.g., `1234567`)
4. Set `CALLMEBOT_APIKEY=1234567` in your environment variables

Reference: [CallMeBot Free WhatsApp API](https://www.callmebot.com/blog/free-api-whatsapp-messages/)

---

## 🚀 Deploy to Railway (Step-by-Step)

### Step 1: Push code to GitHub

```bash
cd d:\whapp_report_dse
git init
git add .
git commit -m "Initial commit: KGBV report automation"
```

Create a new **private** repository on [github.com](https://github.com) and push:

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

### Step 2: Create Railway Project

1. Go to [railway.app](https://railway.app) and log in
2. Click **"New Project"** → **"Deploy from GitHub repo"**
3. Select your repository
4. Railway will auto-detect Python via `Procfile`

### Step 3: Set Environment Variables

1. In Railway dashboard, click your service → **"Variables"** tab
2. Add all variables from the [Environment Variables](#️-environment-variables) table above

### Step 4: Deploy

Railway will automatically build and start the worker. Check the **"Logs"** tab to confirm:
```
🟢 KGBV Report Automation System starting...
Scheduled daily run at: 11:30 UTC (17:00 IST)
Scheduler initialized. Waiting for scheduled time...
```

---

## 🧪 Local Testing

```bash
# Install dependencies
pip install -r requirements.txt

# Copy and fill in environment variables
copy .env.example .env
# Edit .env with your actual credentials

# Run the scheduler
python main.py
```

To test the pipeline **immediately** (without waiting for 5 PM), temporarily edit `SCHEDULE_TIME` in your `.env`:
```
SCHEDULE_TIME=HH:MM   # Set to 2 minutes from now (in UTC)
```

---

## 📄 Log Files

Logs are stored in `logs/app.log` (auto-created). The rotating logger keeps up to **3 × 5 MB** of history.

On Railway, logs are visible in the **Railway dashboard → Logs** tab.

---

## 📝 Sample WhatsApp Report

```
*KGBV Staff Punch Report*
Date: 11-03-2026

Total Staff : 45
Present     : 38 ✅
Absent      : 7 ❌
```

---

## 🛠️ Troubleshooting

| Issue | Solution |
|---|---|
| DB connection fails | Check `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, firewall rules |
| Stored procedure error | Verify the procedure exists in schema `R04` and user has `EXECUTE` permission |
| WhatsApp not receiving | Re-do CallMeBot activation; verify `WHATSAPP_PHONE` format (`+91...`) |
| Railway not running | Check **Logs** tab; ensure `Procfile` says `worker: python main.py` |
| Wrong trigger time | Adjust `SCHEDULE_TIME` env var — value must be in **UTC** (`11:30` = 5 PM IST) |
