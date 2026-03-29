#!/usr/bin/env python3
"""Generate all bot audio files using Sarvam Bulbul voice"""

import os, base64, requests, json
from dotenv import load_dotenv

load_dotenv()

API_KEY  = os.getenv("SARVAM_API_KEY")
AUDIO_DIR = os.path.join(os.path.dirname(__file__), "audio")

# Script lines for each audio file
SCRIPTS = {
    "opening": "Haan ji, namaste! Main Priya bol rahi hoon Smooth Power ki taraf se. Ji hum LED driver manufacture karte hain. Aapko kabhi LED driver ki zaroorat padti hai kya?",

    "pitch": "Acha ji, actually hum thoda alag hain. Hum woh drivers banate hain jo China se nahi milte — jaise dimmable driver, dusk to dawn, flicker free, CCT driver. Toh aap kaunse type ki lights manufacture karte hain?",

    "interested_qty": "Acha bahut achha! Aur roughly monthly kitni quantity chahiye hogi aapko?",

    "interested_product": "Acha samajh gaye ji. Aur koi specific wattage ya model hai jo aapko chahiye?",

    "capture_done": "Perfect ji! Main note kar leti hoon. Hamare senior aapko kal tak call karenge — pricing, samples sab discuss ho jayega. Bahut shukriya aapka. Namaste ji!",

    "not_interested": "Acha ji, koi baat nahi. Lekin agar kabhi dimmable ya flicker free driver ki zaroorat pade — jo China se reliable nahi milta — toh Smooth Power ko zaroor yaad karna. Kya main WhatsApp pe catalog bhej doon aapko?",

    "catalog_yes": "Bilkul ji, abhi bhejti hoon. Aapka din achha ho. Namaste!",

    "catalog_no": "Theek hai ji. Koi zaroorat ho toh zaroor call karna. Namaste!",

    "timeout": "Lagta hai aap busy hain abhi. Hum thodi der baad try karenge. Namaste ji!",

    "invalid": "Sorry ji, thoda clearly bol sakte hain? Main sun rahi hoon.",
}

def generate(name, text):
    print(f"  Generating: {name}...", end=" ")
    resp = requests.post(
        "https://api.sarvam.ai/text-to-speech",
        headers={
            "api-subscription-key": API_KEY,
            "Content-Type": "application/json"
        },
        json={
            "inputs": [text],
            "target_language_code": "hi-IN",
            "speaker": "neha",
            "model": "bulbul:v3",
            "enable_preprocessing": True,
            "pace": 1.1
        }
    )

    if resp.status_code != 200:
        print(f"❌ Error: {resp.status_code} {resp.text}")
        return False

    data = resp.json()
    audio_b64 = data.get("audios", [None])[0]
    if not audio_b64:
        print(f"❌ No audio in response")
        return False

    wav_path = os.path.join(AUDIO_DIR, f"{name}.wav")
    with open(wav_path, "wb") as f:
        f.write(base64.b64decode(audio_b64))
    print(f"✅ saved ({os.path.getsize(wav_path)//1024}KB)")
    return True

if __name__ == "__main__":
    os.makedirs(AUDIO_DIR, exist_ok=True)
    print(f"🎙️  Generating {len(SCRIPTS)} audio files with Sarvam Bulbul voice...\n")
    ok = 0
    for name, text in SCRIPTS.items():
        if generate(name, text):
            ok += 1
    print(f"\n✅ Done! {ok}/{len(SCRIPTS)} files generated in {AUDIO_DIR}")
