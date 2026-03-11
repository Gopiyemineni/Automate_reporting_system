"""
test_whatsapp.py — Quick test: sends a WhatsApp message RIGHT NOW.
Run this to verify Green API is working before using the scheduler.

Usage:
    python test_whatsapp.py
"""

from dotenv import load_dotenv
load_dotenv()

from whatsapp_sender import send_whatsapp_message

print("Sending test WhatsApp message via Green API...")
result = send_whatsapp_message("✅ KGBV Report System — Test message. WhatsApp integration is working!")

if result:
    print("SUCCESS — Check your WhatsApp!")
else:
    print("FAILED — Check the logs above for error details.")
