"""
export.py — Save stored procedure results to CSV and Excel files.

Files are saved in the 'reports/' folder with the date in the filename.
Example output:
    reports/KGBV_Staff_Punch_Report_2026-03-11.csv
    reports/KGBV_Staff_Punch_Report_2026-03-11.xlsx
"""

import os
import csv
from datetime import date
from logger import get_logger

logger = get_logger(__name__)

REPORTS_DIR = "reports"


def _get_file_paths() -> tuple[str, str]:
    """Returns (csv_path, xlsx_path) with today's date in the filename."""
    today = date.today().strftime("%Y-%m-%d")
    base_name = f"KGBV_Staff_Punch_Report_{today}"
    os.makedirs(REPORTS_DIR, exist_ok=True)
    csv_path = os.path.join(REPORTS_DIR, f"{base_name}.csv")
    xlsx_path = os.path.join(REPORTS_DIR, f"{base_name}.xlsx")
    return csv_path, xlsx_path


def save_to_csv(rows: list[dict]) -> str | None:
    """
    Saves the stored procedure result rows to a CSV file.

    Args:
        rows: List of dicts from the stored procedure.

    Returns:
        The file path of the saved CSV, or None on failure.
    """
    if not rows:
        logger.warning("No rows to save — CSV export skipped.")
        return None

    csv_path, _ = _get_file_paths()

    try:
        fieldnames = list(rows[0].keys())
        with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        logger.info("✅ CSV saved: %s (%d rows)", csv_path, len(rows))
        return csv_path

    except Exception as e:
        logger.error("❌ Failed to save CSV: %s", e)
        return None


def save_to_excel(rows: list[dict]) -> str | None:
    """
    Saves the stored procedure result rows to an Excel (.xlsx) file.
    Uses openpyxl directly (no pandas dependency).

    Args:
        rows: List of dicts from the stored procedure.

    Returns:
        The file path of the saved Excel file, or None on failure.
    """
    if not rows:
        logger.warning("No rows to save — Excel export skipped.")
        return None

    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
    except ImportError:
        logger.error("openpyxl is not installed. Run: pip install openpyxl")
        return None

    _, xlsx_path = _get_file_paths()

    try:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Staff Punch Report"

        fieldnames = list(rows[0].keys())

        # --- Header row styling ---
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")

        for col_idx, col_name in enumerate(fieldnames, start=1):
            cell = ws.cell(row=1, column=col_idx, value=col_name)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        # --- Data rows ---
        for row_idx, row_data in enumerate(rows, start=2):
            for col_idx, col_name in enumerate(fieldnames, start=1):
                ws.cell(row=row_idx, column=col_idx, value=row_data.get(col_name))

        # --- Auto-fit column widths ---
        for col_idx, col_name in enumerate(fieldnames, start=1):
            max_len = max(
                len(str(col_name)),
                max((len(str(row.get(col_name, "") or "")) for row in rows), default=0),
            )
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 4, 40)

        wb.save(xlsx_path)
        logger.info("✅ Excel saved: %s (%d rows)", xlsx_path, len(rows))
        return xlsx_path

    except Exception as e:
        logger.error("❌ Failed to save Excel: %s", e)
        return None


def export_report(rows: list[dict]) -> dict[str, str | None]:
    """
    Saves rows to both CSV and Excel.

    Returns:
        dict with keys 'csv' and 'excel', each containing the saved file path or None.
    """
    logger.info("Exporting report to CSV and Excel...")
    csv_path = save_to_csv(rows)
    xlsx_path = save_to_excel(rows)
    return {"csv": csv_path, "excel": xlsx_path}
