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


def send_whatsapp_message(message: str) -> bool:
    """
    Sends a WhatsApp message via Green API.

    Env vars required:
        WHATSAPP_PHONE          — Recipient phone, e.g. +918790309981
        GREENAPI_ID_INSTANCE    — Instance ID from Green API dashboard
        GREENAPI_API_TOKEN      — API token from Green API dashboard

    Returns True on success, False on failure.
    """
    phone = os.environ.get("WHATSAPP_PHONE", "").strip()
    id_instance = os.environ.get("GREENAPI_ID_INSTANCE", "").strip()
    api_token = os.environ.get("GREENAPI_API_TOKEN", "").strip()

    if not phone:
        logger.error("WHATSAPP_PHONE env var is not set.")
        return False
    if not id_instance:
        logger.error("GREENAPI_ID_INSTANCE env var is not set.")
        return False
    if not api_token:
        logger.error("GREENAPI_API_TOKEN env var is not set.")
        return False

    chat_id = _format_chat_id(phone)

    # Use custom API URL if provided (instance-specific), else default
    base_url = os.environ.get(
        "GREENAPI_API_URL", "https://api.green-api.com"
    ).rstrip("/")
    url = f"{base_url}/waInstance{id_instance}/sendMessage/{api_token}"
    payload = {
        "chatId": chat_id,
        "message": message,
    }

    logger.info("Sending WhatsApp message to %s via Green API...", phone)

    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        logger.info("✅ WhatsApp sent! Green API response: %s", data)
        return True

    except requests.exceptions.Timeout:
        logger.error("❌ WhatsApp send failed: Request timed out.")
        return False
    except requests.exceptions.ConnectionError as e:
        logger.error("❌ WhatsApp send failed: Connection error — %s", e)
        return False
    except requests.exceptions.HTTPError as e:
        logger.error("❌ WhatsApp send failed: HTTP error — %s | Body: %s",
                     e, getattr(e.response, 'text', ''))
        return False
    except requests.exceptions.RequestException as e:
        logger.error("❌ WhatsApp send failed: %s", e)
        return False
