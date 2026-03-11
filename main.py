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
from whatsapp_sender import send_whatsapp_message, send_whatsapp_file
from logger import get_logger

# Load .env file (for local development; Railway uses env vars directly)
load_dotenv()

logger = get_logger("main")

# SCHEDULE_TIME env var: IST time in 24h format (e.g. "17:00" = 5:00 PM IST)
# The schedule library uses LOCAL system time.
# Locally (Windows IST) → works as-is.
# On Railway → set TZ=Asia/Kolkata env var so server runs in IST.
SCHEDULE_TIME_IST = os.environ.get("SCHEDULE_TIME", "17:00")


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

    # Step 4: Send Excel file with caption via WhatsApp
    try:
        if xlsx_path:
            # Send Excel file with caption message
            success = send_whatsapp_file(xlsx_path, caption=summary)
            if success:
                logger.info("✅ Pipeline completed. Excel report sent via WhatsApp.")
            else:
                # Fallback: send text message only
                logger.warning("⚠️ File send failed — sending text message only as fallback.")
                send_whatsapp_message(summary)
        else:
            # No Excel file available — send text only
            logger.warning("⚠️ No Excel file — sending text message only.")
            success = send_whatsapp_message(summary)
            if success:
                logger.info("✅ Text message sent via WhatsApp.")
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
    logger.info("Scheduled daily run at: %s IST (local system time)", SCHEDULE_TIME_IST)

    schedule.every().day.at(SCHEDULE_TIME_IST).do(run_report_pipeline)

    logger.info("Scheduler initialized. Waiting for %s IST...", SCHEDULE_TIME_IST)

    # Keep the process alive
    while True:
        schedule.run_pending()
        time.sleep(30)  # Check every 30 seconds


if __name__ == "__main__":
    main()
