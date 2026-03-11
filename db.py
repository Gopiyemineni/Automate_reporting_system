"""
db.py — MySQL database connection and stored procedure execution.
All credentials are loaded from environment variables.
"""

import os
import mysql.connector
from datetime import date
from mysql.connector import Error
from logger import get_logger

logger = get_logger(__name__)


def get_db_config() -> dict:
    """Build MySQL connection config from environment variables."""
    return {
        "host": os.environ["DB_HOST"],
        "port": int(os.environ.get("DB_PORT", 3306)),
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
        "database": os.environ.get("DB_NAME", "data_load"),
        "connection_timeout": 30,
    }


def execute_punch_report() -> list[dict]:
    """
    Connects to MySQL, executes the staff punch report stored procedure,
    and returns all result rows as a list of dicts.

    Returns:
        list[dict]: Each dict represents one row from the stored procedure result.

    Raises:
        mysql.connector.Error: On any database or connection failure.
    """
    connection = None
    cursor = None

    try:
        logger.info("Connecting to MySQL database...")
        config = get_db_config()
        connection = mysql.connector.connect(**config)

        if not connection.is_connected():
            raise Error("Connection object created but not connected.")

        logger.info(
            "Connected to MySQL server: %s:%s (DB: %s)",
            config["host"],
            config["port"],
            config["database"],
        )

        cursor = connection.cursor(dictionary=True)

        today = date.today().strftime("%Y-%m-%d")
        logger.info(
            "Executing stored procedure with date: %s", today
        )
        cursor.callproc(
            "data_load.Usp_get_kgbvsssa_schoolstaff_punchreport",
            [today]
        )

        rows = []
        # Stored procedures may return multiple result sets; collect all
        for result_set in cursor.stored_results():
            fetched = result_set.fetchall()
            rows.extend(fetched)
            logger.debug("Fetched %d rows from a result set.", len(fetched))

        logger.info("Stored procedure executed successfully. Total rows fetched: %d", len(rows))
        return rows

    except Error as e:
        logger.error("Database error during stored procedure execution: %s", e)
        raise

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
            logger.info("MySQL connection closed.")
