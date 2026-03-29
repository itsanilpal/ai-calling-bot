# AI Calling Bot 📞
AI-powered outbound sales calling bot in Hindi — built for **Smooth Power Pvt. Ltd.**

Calls potential LED driver customers, speaks naturally in Hindi using Sarvam AI voice, understands their spoken responses, and logs hot leads automatically.

## How It Works
```
Lead list → Twilio dials number → Neha (Sarvam AI) speaks Hindi script
→ Customer replies in speech → Sarvam STT transcribes → Bot responds
→ Interested? → Lead saved + team notified
```

## Features
- 🎙️ Natural Hindi voice (Sarvam Bulbul v3 — "Neha")
- 🧠 Speech recognition via Sarvam STT
- 📞 Outbound calling via Twilio
- 💾 Auto-saves hot leads to JSON
- 🔄 Conversational flow — no button pressing needed
- 🌐 Flask webhook server + Cloudflare tunnel

## Stack
`Python` · `Flask` · `Twilio` · `Sarvam AI` · `Cloudflare Tunnel`

## Setup
```bash
pip install flask twilio requests python-dotenv

# Create .env with:
SARVAM_API_KEY=your_key
TWILIO_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TWILIO_PHONE=+1xxxxxxxxxx
WEBHOOK_BASE_URL=https://your-tunnel-url.trycloudflare.com

# Generate audio files
python generate_audio_sarvam.py

# Start webhook server
python webhook_server.py

# Make a call
python make_call_twilio.py 9876543210
```

## Call Flow
```
1. Opening  → "Namaste, main Smooth Power se baat kar rahi hoon..."
2. Pitch    → Explains rare/specialized LED drivers
3. Qualify  → Which product? What quantity?
4. Close    → Team will call back / Send catalog
```

## Built By
Anil Pal @ [Smooth Power Pvt. Ltd.](https://smoothpower.in) — Ghaziabad, India
