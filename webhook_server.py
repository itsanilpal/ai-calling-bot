#!/usr/bin/env python3
"""
Smooth Power Calling Bot — Conversational Webhook (Twilio + Sarvam STT)
Customer speaks → Sarvam transcribes → bot responds
"""

import os
import json
import requests
import base64
from flask import Flask, request, Response, send_from_directory
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
AUDIO_DIR    = os.path.join(os.path.dirname(__file__), "audio")
RESULTS_FILE = os.path.join(os.path.dirname(__file__), "call_results.json")
BASE_URL     = os.getenv("WEBHOOK_BASE_URL", "http://localhost:5055")
SARVAM_KEY   = os.getenv("SARVAM_API_KEY")
TWILIO_SID   = os.getenv("TWILIO_SID")
TWILIO_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")


# ── TwiML helpers ──────────────────────────────────────────────
def twiml(*tags):
    inner = "\n".join(tags)
    return Response(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<Response>\n{inner}\n</Response>',
        mimetype="text/xml"
    )

def play(filename):
    return f'  <Play>{BASE_URL}/audio/{filename}.wav</Play>'

def record(action, max_length=6, silence=2):
    """Record customer speech, then POST recording URL to action"""
    return (
        f'  <Record action="{BASE_URL}{action}" method="POST" '
        f'maxLength="{max_length}" timeout="{silence}" '
        f'playBeep="false" trim="trim-silence"/>'
    )

def gather_speech(action, audio_file, max_length=6):
    """Play audio then record response"""
    return "\n".join([
        play(audio_file),
        record(action, max_length=max_length)
    ])


# ── Sarvam STT ─────────────────────────────────────────────────
def transcribe(recording_url):
    """Download Twilio recording and send to Sarvam STT"""
    try:
        # Download recording from Twilio (needs auth)
        resp = requests.get(
            recording_url + ".wav",
            auth=(TWILIO_SID, TWILIO_TOKEN),
            timeout=10
        )
        if resp.status_code != 200:
            print(f"  ❌ Could not download recording: {resp.status_code}")
            return ""

        # Send to Sarvam STT
        stt_resp = requests.post(
            "https://api.sarvam.ai/speech-to-text",
            headers={"api-subscription-key": SARVAM_KEY},
            files={"file": ("audio.wav", resp.content, "audio/wav")},
            data={"language_code": "hi-IN", "model": "saarika:v2"}
        )
        if stt_resp.status_code == 200:
            transcript = stt_resp.json().get("transcript", "").lower().strip()
            print(f"  🎤 Heard: '{transcript}'")
            return transcript
        else:
            print(f"  ❌ STT error: {stt_resp.text}")
            return ""
    except Exception as e:
        print(f"  ❌ Transcribe error: {e}")
        return ""


def is_yes(text):
    yes_words = ["haan", "han", "ha", "yes", "bilkul", "zaroor", "chahiye",
                 "chahte", "chahta", "requirement", "chahiye", "theek", "okay",
                 "ok", "sahi", "accha", "achha", "bataiye", "batao", "send"]
    return any(w in text for w in yes_words)

def is_no(text):
    no_words = ["nahi", "nahin", "no", "nope", "mat", "nai", "abhi nahi",
                "zaroorat nahi", "nhi", "need nahi"]
    return any(w in text for w in no_words)


def save_result(data):
    results = []
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE) as f:
            try: results = json.load(f)
            except: results = []
    results.append(data)
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)


# ── Audio file server ──────────────────────────────────────────
@app.route("/audio/<filename>")
def serve_audio(filename):
    return send_from_directory(AUDIO_DIR, filename)


# ── Step 1: Opening + record response ─────────────────────────
@app.route("/call/start", methods=["GET", "POST"])
def call_start():
    phone = request.values.get("From", request.values.get("CallFrom", "unknown"))
    print(f"\n📞 Call connected: {phone}")
    return twiml(gather_speech("/call/after_opening", "opening", max_length=5))


# ── Step 2: Did they say yes/no to requirement? ────────────────
@app.route("/call/after_opening", methods=["GET", "POST"])
def after_opening():
    phone = request.values.get("From", request.values.get("CallFrom", "unknown"))
    recording_url = request.values.get("RecordingUrl", "")

    transcript = transcribe(recording_url) if recording_url else ""

    if is_yes(transcript) or transcript == "":
        # Yes or unclear → give pitch anyway
        return twiml(gather_speech("/call/after_pitch", "pitch", max_length=8))
    elif is_no(transcript):
        return twiml(gather_speech("/call/after_not_interested", "not_interested", max_length=5))
    else:
        return twiml(gather_speech("/call/after_pitch", "pitch", max_length=8))


# ── Step 3: After pitch — interested in specific product? ──────
@app.route("/call/after_pitch", methods=["GET", "POST"])
def after_pitch():
    phone = request.values.get("From", request.values.get("CallFrom", "unknown"))
    recording_url = request.values.get("RecordingUrl", "")

    transcript = transcribe(recording_url) if recording_url else ""

    if is_no(transcript):
        return twiml(gather_speech("/call/after_not_interested", "not_interested", max_length=5))
    else:
        # Interested — ask quantity
        return twiml(gather_speech("/call/save_lead", "interested_qty", max_length=8))


# ── Step 4: Save lead ──────────────────────────────────────────
@app.route("/call/save_lead", methods=["GET", "POST"])
def save_lead():
    phone = request.values.get("From", request.values.get("CallFrom", "unknown"))
    recording_url = request.values.get("RecordingUrl", "")
    transcript = transcribe(recording_url) if recording_url else ""

    save_result({
        "phone": phone,
        "timestamp": datetime.now().isoformat(),
        "interested": True,
        "said": transcript,
        "status": "HOT LEAD"
    })
    print(f"\n⭐ HOT LEAD: {phone} | Said: '{transcript}'")
    return twiml(play("capture_done"))


# ── Not interested → catalog? ──────────────────────────────────
@app.route("/call/after_not_interested", methods=["GET", "POST"])
def after_not_interested():
    phone = request.values.get("From", request.values.get("CallFrom", "unknown"))
    recording_url = request.values.get("RecordingUrl", "")
    transcript = transcribe(recording_url) if recording_url else ""

    if is_yes(transcript):
        save_result({"phone": phone, "timestamp": datetime.now().isoformat(),
                     "interested": False, "catalog_requested": True, "status": "Catalog requested"})
        print(f"  📋 Catalog: {phone}")
        return twiml(play("catalog_yes"))
    else:
        save_result({"phone": phone, "timestamp": datetime.now().isoformat(),
                     "interested": False, "catalog_requested": False, "status": "Not interested"})
        return twiml(play("catalog_no"))


# ── Status callback ────────────────────────────────────────────
@app.route("/call/status", methods=["GET", "POST"])
def call_status():
    status = request.values.get("CallStatus", "unknown")
    phone  = request.values.get("To", "unknown")
    print(f"  Status: {status} | {phone}")
    return "OK", 200


# ── Health ─────────────────────────────────────────────────────
@app.route("/")
def health():
    return {"status": "Smooth Power Bot Running", "audio_dir": AUDIO_DIR}, 200


if __name__ == "__main__":
    print("🚀 Smooth Power Conversational Bot starting...")
    print(f"   Base URL: {BASE_URL}")
    app.run(host="0.0.0.0", port=5055, debug=False)
