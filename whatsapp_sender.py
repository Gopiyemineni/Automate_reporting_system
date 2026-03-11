"""
whatsapp_sender.py — Send WhatsApp messages using pywhatkit.

pywhatkit uses web.whatsapp.com via a browser session to send messages.

Requirements:
  - Google Chrome or Chromium must be installed.
  - WhatsApp Web must be logged in and the session kept active in the browser.

On Railway (headless Linux): pywhatkit needs a virtual display (Xvfb) and
Chrome installed. The nixpacks build config handles this automatically via
the packages listed in nixpacks.toml.

For local use: just make sure Chrome is installed and WhatsApp Web is logged in.
"""

import os
import pywhatkit
from datetime import datetime, timezone, timedelta
from logger import get_logger

logger = get_logger(__name__)

# IST offset = UTC+5:30
IST = timezone(timedelta(hours=5, minutes=30))


def send_whatsapp_message(message: str) -> bool:
    """
    Sends a WhatsApp message to the configured phone number using pywhatkit.

    Environment variables required:
        WHATSAPP_PHONE — Recipient phone number with country code, e.g. +919876543210

    Args:
        message: The plain-text message to send.

    Returns:
        True if the message was dispatched successfully, False otherwise.
    """
    phone = os.environ.get("WHATSAPP_PHONE", "").strip()

    if not phone:
        logger.error("WHATSAPP_PHONE environment variable is not set.")
        return False

    # Get current IST time and schedule message to send 2 minutes from now
    now_ist = datetime.now(IST)
    send_hour = now_ist.hour
    send_minute = now_ist.minute + 2

    # Handle minute overflow
    if send_minute >= 60:
        send_minute -= 60
        send_hour = (send_hour + 1) % 24

    logger.info(
        "Sending WhatsApp message to %s at %02d:%02d IST via pywhatkit...",
        phone, send_hour, send_minute,
    )

    try:
        pywhatkit.sendwhatmsg(
            phone_no=phone,
            message=message,
            time_hour=send_hour,
            time_min=send_minute,
            wait_time=20,       # Seconds to wait for WhatsApp Web to load
            tab_close=True,     # Close browser tab after sending
            close_time=3,       # Seconds to wait before closing tab
        )
        logger.info("✅ WhatsApp message sent successfully via pywhatkit.")
        return True

    except Exception as e:
        logger.error("❌ WhatsApp send failed via pywhatkit: %s", e)
        return False
