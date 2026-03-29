#!/usr/bin/env python3
"""Make outbound call via Twilio → Smooth Power bot"""

import sys
from twilio.rest import Client
from dotenv import load_dotenv
import os

load_dotenv()

TWILIO_SID   = os.getenv("TWILIO_SID")
TWILIO_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE = os.getenv("TWILIO_PHONE")
WEBHOOK_URL  = os.getenv("WEBHOOK_BASE_URL")

client = Client(TWILIO_SID, TWILIO_TOKEN)

def call(to_number):
    if not to_number.startswith("+"):
        to_number = "+91" + to_number.lstrip("0")

    print(f"📞 Dialing {to_number} via Twilio...")
    call = client.calls.create(
        to=to_number,
        from_=TWILIO_PHONE,
        url=f"{WEBHOOK_URL}/call/start",
        status_callback=f"{WEBHOOK_URL}/call/status",
        status_callback_method="POST"
    )
    print(f"✅ Call initiated! SID: {call.sid}")
    print(f"   Status: {call.status}")
    return call.sid

if __name__ == "__main__":
    number = sys.argv[1] if len(sys.argv) > 1 else "8802095372"
    call(number)
