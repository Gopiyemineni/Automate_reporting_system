"""
report.py — Report data processing and summary formatting.
Takes raw rows from the stored procedure and produces a formatted message.
"""

from datetime import date
from logger import get_logger

logger = get_logger(__name__)


def generate_summary(rows: list[dict]) -> str:
    """
    Generates a WhatsApp-ready summary message from stored procedure result rows.

    The stored procedure result is expected to contain attendance records.
    This function attempts to derive totals from the data, handling various
    possible column naming conventions from the stored procedure.

    Args:
        rows: List of dicts (rows) returned by the stored procedure.

    Returns:
        Formatted report string.
    """
    if not rows:
        logger.warning("No data rows received from stored procedure.")
        report_date = date.today().strftime("%d-%m-%Y")
        return (
            f"*KGBV Staff Punch Report*\n"
            f"Date: {report_date}\n\n"
            f"⚠️ No attendance data available for today."
        )

    report_date = date.today().strftime("%d-%m-%Y")
    total_staff = len(rows)

    # Try to count present/absent by inspecting common column names
    # Columns may be named: status, punch_status, attendance_status, etc.
    status_col = None
    for candidate in ("status", "punch_status", "attendance_status", "att_status",
                      "Status", "PunchStatus", "AttendanceStatus"):
        if candidate in rows[0]:
            status_col = candidate
            break

    if status_col:
        present_keywords = {"present", "p", "in", "1"}
        absent_keywords = {"absent", "a", "out", "0"}

        present = sum(
            1 for r in rows
            if str(r.get(status_col, "")).strip().lower() in present_keywords
        )
        absent = sum(
            1 for r in rows
            if str(r.get(status_col, "")).strip().lower() in absent_keywords
        )
        # Any rows not explicitly classified
        unclassified = total_staff - present - absent
    else:
        # If no recognizable status column, try counting non-null punch times
        punch_col = None
        for candidate in ("punch_in", "in_time", "punch_time", "punchtime",
                          "PunchIn", "InTime", "PunchTime"):
            if candidate in rows[0]:
                punch_col = candidate
                break

        if punch_col:
            present = sum(1 for r in rows if r.get(punch_col) is not None)
            absent = total_staff - present
            unclassified = 0
        else:
            # Fall back: show total only and list all column names for debugging
            logger.warning(
                "Could not identify status/punch column. Available columns: %s",
                list(rows[0].keys()),
            )
            present = absent = unclassified = None

    # --- Build message ---
    lines = [
        "*KGBV Staff Punch Report*",
        f"Date: {report_date}",
        "",
        f"Total Staff : {total_staff}",
    ]

    if present is not None:
        lines.append(f"Present     : {present} ✅")
        lines.append(f"Absent      : {absent} ❌")
        if unclassified and unclassified > 0:
            lines.append(f"Unverified  : {unclassified} ⏳")
    else:
        lines.append("(Status breakdown unavailable — check column mapping)")

    # Optionally surface a few columns for debugging if in dev mode
    message = "\n".join(lines)
    logger.info("Report summary generated:\n%s", message)
    return message
