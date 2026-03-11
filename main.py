"""
main.py — Entry point for the KGBV Staff Punch Report Automation System.

Scheduler runs the full pipeline once every day at 17:00 IST (5:00 PM).
The process runs indefinitely — designed for Railway cloud deployment.

Pipeline:
  1. Connect to MySQL database & execute stored procedure
  2. Save results to CSV and Excel files
  3. Generate formatted summary
  4. Send summary to WhatsApp via pywhatkit
"""

import os
import time
import schedule
from datetime import datetime
from dotenv import load_dotenv

from db import execute_punch_report
from export import export_report
from report import generate_summary
from whatsapp_sender import send_whatsapp_message
from logger import get_logger

# Load .env file (for local development; Railway uses env vars directly)
load_dotenv()

logger = get_logger("main")

# --- Schedule time in IST (set this as IST time, e.g. "18:30" for 6:30 PM IST) ---
# SCHEDULE_TIME env var format: "HH:MM" in 24h IST.
# Default: 17:00 IST (5:00 PM)
SCHEDULE_TIME_IST = os.environ.get("SCHEDULE_TIME", "17:00")


def _ist_to_utc(ist_time_str: str) -> str:
    """Convert 'HH:MM' IST string to 'HH:MM' UTC string for the scheduler."""
    try:
        h, m = map(int, ist_time_str.split(":"))
        total_minutes = h * 60 + m - 330  # subtract IST offset (UTC+5:30 = 330 min)
        if total_minutes < 0:
            total_minutes += 1440  # wrap around midnight
        return f"{(total_minutes // 60) % 24:02d}:{total_minutes % 60:02d}"
    except Exception:
        return "11:30"  # fallback default


SCHEDULE_TIME_UTC = _ist_to_utc(SCHEDULE_TIME_IST)


def run_report_pipeline() -> None:
    """
    Full pipeline:
      1. Fetch data from MySQL stored procedure
      2. Save to CSV + Excel
      3. Format WhatsApp summary
      4. Send WhatsApp message
    All errors are caught and logged without crashing the scheduler loop.
    """
    run_start = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    logger.info("=" * 60)
    logger.info("🚀 Report pipeline started at %s", run_start)

    # Step 1: Fetch data from database
    rows = None
    try:
        rows = execute_punch_report()
    except Exception as db_err:
        logger.error("❌ STEP 1 FAILED — Database error: %s", db_err)
        _send_error_notification(f"Database error: {db_err}")
        logger.info("Pipeline aborted due to database failure.")
        logger.info("=" * 60)
        return

    # Step 2: Save results to CSV and Excel
    try:
        exported = export_report(rows)
        csv_path  = exported.get("csv")
        xlsx_path = exported.get("excel")
        if csv_path:
            logger.info("📄 CSV  saved: %s", csv_path)
        if xlsx_path:
            logger.info("📊 Excel saved: %s", xlsx_path)
    except Exception as export_err:
        # Export failure is non-fatal — log and continue
        logger.error("⚠️  STEP 2 WARNING — Export error (continuing): %s", export_err)

    # Step 3: Generate report summary
    try:
        summary = generate_summary(rows)
    except Exception as report_err:
        logger.error("❌ STEP 3 FAILED — Report generation error: %s", report_err)
        _send_error_notification(f"Report generation error: {report_err}")
        logger.info("Pipeline aborted due to report generation failure.")
        logger.info("=" * 60)
        return

    # Step 4: Send WhatsApp message
    try:
        success = send_whatsapp_message(summary)
        if success:
            logger.info("✅ Pipeline completed successfully. Report sent via WhatsApp.")
        else:
            logger.error("❌ STEP 4 FAILED — WhatsApp message was not delivered.")
    except Exception as wa_err:
        logger.error("❌ STEP 4 FAILED — WhatsApp send exception: %s", wa_err)

    logger.info("=" * 60)


def _send_error_notification(error_detail: str) -> None:
    """Attempt to send an error alert via WhatsApp."""
    try:
        error_msg = (
            f"⛔ *KGBV Report Automation Error*\n"
            f"Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}\n\n"
            f"{error_detail}\n\n"
            f"Please check Railway logs for details."
        )
        send_whatsapp_message(error_msg)
    except Exception:
        logger.warning("Could not send error notification via WhatsApp.")


def main() -> None:
    logger.info("🟢 KGBV Report Automation System starting...")
    logger.info("Scheduled daily run at: %s IST (%s UTC)",
                SCHEDULE_TIME_IST, SCHEDULE_TIME_UTC)

    schedule.every().day.at(SCHEDULE_TIME_UTC).do(run_report_pipeline)

    logger.info("Scheduler initialized. Waiting for scheduled time...")

    # Keep the process alive
    while True:
        schedule.run_pending()
        time.sleep(30)  # Check every 30 seconds


if __name__ == "__main__":
    main()
