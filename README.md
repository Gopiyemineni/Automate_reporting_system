# Attendance report system  — WhatsApp Automation System

Automated daily attendance report system that:
1. Runs a MySQL stored procedure at **5:00 PM IST** every day with today's date
2. Saves the full report to **CSV and Excel** files
3. Sends a WhatsApp notification via **pywhatkit**
4. Hosted on **Railway** — runs 24/7 without a local laptop

---

## 📁 Project Structure

```
whapp_report_dse/
├── main.py              # Scheduler entry point
├── db.py                # MySQL connection + stored procedure (with date param)
├── export.py            # Saves results to CSV and Excel
├── report.py            # Builds simple WhatsApp message
├── whatsapp_sender.py   # pywhatkit WhatsApp sender
├── logger.py            # Logging setup
├── requirements.txt     # Python dependencies
├── Procfile             # Railway worker definition
├── railway.toml         # Railway auto-restart config
├── nixpacks.toml        # Installs Chromium + Xvfb for Railway
├── .env.example         # Environment variable template
└── logs/                # Log files (auto-created)
└── reports/             # Daily CSV + Excel files (auto-created)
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
| `DB_NAME` | Database/schema name | `data_load` |
| `WHATSAPP_PHONE` | Recipient phone with country code | `+919876543210` |
| `SCHEDULE_TIME` | UTC time to run (HH:MM) | `11:30` (= 5 PM IST) |

---

## Pipeline (Daily at 5 PM IST)

```
1. Connect to MySQL
2. CALL data_load.Usp_get_kgbvsssa_schoolstaff_punchreport('YYYY-MM-DD')
3. Save → reports/KGBV_Staff_Punch_Report_YYYY-MM-DD.csv
          reports/KGBV_Staff_Punch_Report_YYYY-MM-DD.xlsx
4. Send WhatsApp:
      KGBV Staff Punch Report
      Date: DD-MM-YYYY
```

---

## 🚀 Deploy to Railway (Step-by-Step)

### Step 1: Push code to GitHub

```bash
cd d:\whapp_report_dse
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

### Step 2: Create Railway Project

1. Go to [railway.app](https://railway.app) and log in
2. Click **"New Project"** → **"Deploy from GitHub repo"**
3. Select your repository

### Step 3: Set Environment Variables

In Railway dashboard → your service → **"Variables"** tab, add all variables from the table above.

### Step 4: Deploy & Verify

Check **Logs** tab for:
```
🟢 KGBV Report Automation System starting...
Scheduled daily run at: 11:30 UTC (17:00 IST)
Scheduler initialized. Waiting for scheduled time...
```

---

## 🧪 Local Testing

```bash
pip install -r requirements.txt
copy .env.example .env   # Fill in your credentials
python main.py
```

To test immediately, set `SCHEDULE_TIME` in `.env` to 2 minutes from now (in UTC).

> **Note:** pywhatkit opens Chrome and sends via WhatsApp Web. Make sure Chrome is installed and WhatsApp Web is logged in before running locally.

---

## � Log & Report Files

| Path | Contents |
|---|---|
| `logs/app.log` | Execution logs (rotating, max 3 × 5 MB) |
| `reports/KGBV_Staff_Punch_Report_YYYY-MM-DD.csv` | Full attendance data (CSV) |
| `reports/KGBV_Staff_Punch_Report_YYYY-MM-DD.xlsx` | Full attendance data (Excel, styled) |

---

## 🛠️ Troubleshooting

| Issue | Solution |
|---|---|
| DB connection fails | Check `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, firewall rules |
| Stored procedure error | Verify proc exists in `data_load` schema and user has `EXECUTE` permission |
| WhatsApp not sending | Ensure Chrome is installed; WhatsApp Web is logged in |
| Railway not running | Check **Logs** tab; ensure `Procfile` says `worker: xvfb-run ... python main.py` |
| Wrong trigger time | `SCHEDULE_TIME` must be in **UTC** — `11:30 UTC = 5:00 PM IST` |
