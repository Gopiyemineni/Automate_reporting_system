"""
whatsapp_sender.py — Send WhatsApp messages using the CallMeBot free API.

Setup instructions (one-time, done by user):
  1. Save the phone number +34 644 71 02 96 in your contacts.
  2. Send the message "I allow callmebot to send me messages" on WhatsApp.
  3. You'll receive an API key back. Set it as the CALLMEBOT_APIKEY env var.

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
    Sends a WhatsApp message to the configured phone number via CallMeBot API.

    Environment variables required:
        WHATSAPP_PHONE  — Recipient phone number with country code, e.g. +919876543210
        CALLMEBOT_APIKEY — API key obtained from CallMeBot setup

    Args:
        message: The plain-text (or WhatsApp markdown) message to send.

    Returns:
        True if the message was sent successfully, False otherwise.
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

        response_text = response.text.strip()
        logger.info("CallMeBot API response [%d]: %s", response.status_code, response_text)

        # CallMeBot returns "Message queued" or similar on success
        if response.status_code == 200:
            logger.info("✅ WhatsApp message sent successfully.")
            return True
        else:
            logger.error("❌ Unexpected status code from CallMeBot: %d", response.status_code)
            return False

    except requests.exceptions.Timeout:
        logger.error("❌ WhatsApp send failed: Request timed out after %ds.", REQUEST_TIMEOUT_SECONDS)
        return False
    except requests.exceptions.ConnectionError as e:
        logger.error("❌ WhatsApp send failed: Connection error — %s", e)
        return False
    except requests.exceptions.HTTPError as e:
        logger.error("❌ WhatsApp send failed: HTTP error — %s", e)
        return False
    except requests.exceptions.RequestException as e:
        logger.error("❌ WhatsApp send failed: Unexpected error — %s", e)
        return False
