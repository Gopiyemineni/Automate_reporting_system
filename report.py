"""
report.py — Builds the WhatsApp caption sent with the Excel attachment.
"""

from datetime import date
from logger import get_logger

logger = get_logger(__name__)


def generate_summary(rows: list[dict]) -> str:
    """Returns the caption that accompanies the Excel file on WhatsApp."""
    report_date = date.today().strftime("%d-%m-%Y")
    message = (
        f"KGBV Staff Punch Report\n"
        f"Date: {report_date}\n"
        f"Please find the attached report"
    )
    logger.info("WhatsApp caption prepared: %s", message)
    return message
