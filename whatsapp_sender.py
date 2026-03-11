"""
whatsapp_sender.py — Send WhatsApp messages using Green API.

Green API: Free tier — 1,500 messages/month.
No browser, no WhatsApp Web login after initial QR pairing.
Sends directly to mobile WhatsApp.

One-time setup:
  1. Sign up at https://green-api.com (free)
  2. Create an instance → Scan QR code once with your phone
  3. Copy ID_INSTANCE and API_TOKEN_INSTANCE into your env vars

Docs: https://green-api.com/en/docs/api/sending/SendMessage/
"""

import os
import requests
from logger import get_logger

logger = get_logger(__name__)


def _format_chat_id(phone: str) -> str:
    """
    Convert phone number to Green API chatId format.
    e.g. +918790309981 → 918790309981@c.us
    """
    return phone.lstrip("+") + "@c.us"


def _get_credentials():
    """Returns (phone, id_instance, api_token, base_url) from env vars."""
    phone = os.environ.get("WHATSAPP_PHONE", "").strip()
    id_instance = os.environ.get("GREENAPI_ID_INSTANCE", "").strip()
    api_token = os.environ.get("GREENAPI_API_TOKEN", "").strip()
    base_url = os.environ.get("GREENAPI_API_URL", "https://api.green-api.com").rstrip("/")
    return phone, id_instance, api_token, base_url


def send_whatsapp_message(message: str) -> bool:
    """
    Sends a WhatsApp text message via Green API.
    Returns True on success, False on failure.
    """
    phone, id_instance, api_token, base_url = _get_credentials()

    if not all([phone, id_instance, api_token]):
        logger.error("Missing required env vars: WHATSAPP_PHONE, GREENAPI_ID_INSTANCE, GREENAPI_API_TOKEN")
        return False

    chat_id = _format_chat_id(phone)
    url = f"{base_url}/waInstance{id_instance}/sendMessage/{api_token}"
    payload = {"chatId": chat_id, "message": message}

    logger.info("Sending WhatsApp message to %s via Green API...", phone)

    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        logger.info("✅ WhatsApp sent! Green API response: %s", response.json())
        return True
    except requests.exceptions.RequestException as e:
        logger.error("❌ WhatsApp message failed: %s", e)
        return False


def send_whatsapp_file(file_path: str, caption: str = "") -> bool:
    """
    Sends a file (e.g. Excel report) as a WhatsApp attachment via Green API.

    Uses the sendFileByUpload endpoint with multipart/form-data.

    Args:
        file_path: Absolute or relative path to the file to send.
        caption:   Optional caption shown below the file.

    Returns True on success, False on failure.
    """
    phone, id_instance, api_token, base_url = _get_credentials()

    if not all([phone, id_instance, api_token]):
        logger.error("Missing required env vars for file upload.")
        return False

    if not os.path.isfile(file_path):
        logger.error("❌ File not found: %s", file_path)
        return False

    chat_id = _format_chat_id(phone)
    url = f"{base_url}/waInstance{id_instance}/sendFileByUpload/{api_token}"
    file_name = os.path.basename(file_path)

    logger.info("Sending Excel file '%s' to %s via Green API...", file_name, phone)

    try:
        with open(file_path, "rb") as f:
            files = {
                "file": (
                    file_name,
                    f,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            }
            data = {"chatId": chat_id, "caption": caption}
            response = requests.post(url, data=data, files=files, timeout=60)

        response.raise_for_status()
        logger.info("✅ Excel file sent! Green API response: %s", response.json())
        return True

    except requests.exceptions.RequestException as e:
        logger.error("❌ File send failed: %s", e)
        return False
