"""
whatsapp_sender.py — Send WhatsApp messages using the CallMeBot free API.

CallMeBot sends directly to your mobile WhatsApp app.
No browser. No WhatsApp Web login needed. Works on Railway cloud too.

One-time setup (do this once on your phone):
  1. Save +34 644 71 02 96 in your contacts as "CallMeBot"
  2. Send this WhatsApp message to that number:
       I allow callmebot to send me messages
  3. You will receive your API key. Set it as CALLMEBOT_APIKEY env var.

Reference: https://www.callmebot.com/blog/free-api-whatsapp-messages/
"""

import os
import urllib.parse
import requests
from logger import get_logger

logger = get_logger(__name__)

CALLMEBOT_ENDPOINT = "https://api.callmebot.com/whatsapp.php"
REQUEST_TIMEOUT_SECONDS = 30


def send_whatsapp_message(message: str) -> bool:
    """
    Sends a WhatsApp message to the configured phone via CallMeBot API.

    Env vars required:
        WHATSAPP_PHONE    — e.g. +918790309981
        CALLMEBOT_APIKEY  — key received from CallMeBot activation

    Returns True on success, False on failure.
    """
    phone = os.environ.get("WHATSAPP_PHONE", "").strip()
    api_key = os.environ.get("CALLMEBOT_APIKEY", "").strip()

    if not phone:
        logger.error("WHATSAPP_PHONE environment variable is not set.")
        return False
    if not api_key:
        logger.error("CALLMEBOT_APIKEY environment variable is not set.")
        return False

    encoded_message = urllib.parse.quote(message)
    url = f"{CALLMEBOT_ENDPOINT}?phone={phone}&text={encoded_message}&apikey={api_key}"

    logger.info("Sending WhatsApp message to %s via CallMeBot...", phone)

    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        logger.info("✅ WhatsApp sent! CallMeBot response [%d]: %s",
                    response.status_code, response.text.strip())
        return True

    except requests.exceptions.Timeout:
        logger.error("❌ WhatsApp send failed: Request timed out.")
        return False
    except requests.exceptions.ConnectionError as e:
        logger.error("❌ WhatsApp send failed: Connection error — %s", e)
        return False
    except requests.exceptions.HTTPError as e:
        logger.error("❌ WhatsApp send failed: HTTP error — %s", e)
        return False
    except requests.exceptions.RequestException as e:
        logger.error("❌ WhatsApp send failed: %s", e)
        return False
