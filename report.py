"""
report.py — Builds the simple WhatsApp notification message.
Just the report name and date — no data breakdown.
"""

from datetime import date
from logger import get_logger

logger = get_logger(__name__)


def generate_summary(rows: list[dict]) -> str:
    """Returns a simple report-name message for WhatsApp."""
    report_date = date.today().strftime("%d-%m-%Y")
    message = f"KGBV Staff Punch Report\nDate: {report_date}"
    logger.info("WhatsApp message prepared: %s", message)
    return message
