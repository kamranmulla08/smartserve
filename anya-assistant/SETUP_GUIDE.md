# 🤖 Anya AI Assistant — Setup Guide

Welcome! This guide walks you through getting Anya running on your Windows
laptop, step by step. No prior experience assumed — just follow in order.

---

## Part 1: Install Python (if you don't have it)

1. Go to https://www.python.org/downloads/
2. Download **Python 3.11 or 3.12** (avoid 3.13+ for now — some voice libraries
   don't support it yet)
3. Run the installer. **IMPORTANT:** Check the box that says
   **"Add Python to PATH"** before clicking Install.
4. To verify it worked, open Command Prompt (search "cmd" in the Start menu)
   and type:
   ```
   python --version
   ```
   You should see something like `Python 3.11.9`.

---

## Part 2: Get Your Project Folder Ready

1. Extract/copy the entire `anya-assistant` folder to somewhere easy to find,
   like `C:\Users\YourName\anya-assistant`
2. Open Command Prompt and navigate there:
   ```
   cd C:\Users\YourName\anya-assistant
   ```

---

## Part 3: Install Required Packages

In Command Prompt, inside the `anya-assistant` folder, run:

```
pip install -r requirements.txt
```

This installs everything Anya needs. It may take a few minutes.

**If PyAudio fails to install** (a common Windows hiccup), run this instead:
```
pip install pipwin
pipwin install pyaudio
```

---

## Part 4: Get Your API Keys

### Required: Claude API Key (Anya's brain)
1. Go to https://console.anthropic.com
2. Sign up / log in
3. Click **API Keys** in the sidebar → **Create Key**
4. Copy the key (starts with `sk-ant-...`)
5. Add billing info under **Billing** (personal use typically costs $1-5/month)

### Optional: OpenWeather API Key (for weather briefing)
1. Go to https://openweathermap.org/api
2. Sign up for a free account
3. Go to **API Keys** tab, copy your default key
   (Note: new keys take up to 2 hours to activate)

### Optional: NewsAPI Key (for news briefing)
1. Go to https://newsapi.org/register
2. Sign up for a free account
3. Copy your API key from the dashboard

### Optional: Picovoice/Porcupine Key (for "Anya" wake word)
1. Go to https://console.picovoice.ai
2. Sign up for a free account
3. Copy your **Access Key** from the dashboard
4. **To make the wake word actually say "Anya"** (not the placeholder "computer"):
   - In the Picovoice console, go to **Porcupine** → **Create Wake Word**
   - Type `Anya`, select **Windows** as the platform
   - Train it (takes a minute), then download the `.ppn` file
   - Put that file in the `config/` folder as `anya_windows.ppn`
   - Open `src/wake_word.py` and change this line:
     ```python
     keyword_paths = config.CUSTOM_WAKE_WORD_PATH if hasattr(...)
     ```
     to point to `config/anya_windows.ppn` (see comments in that file)

*(Until you do this, Anya will respond to the word "computer" as a stand-in —
fully functional, just not literally the name "Anya" yet.)*

---

## Part 5: Add Your Keys to the Project

1. In the `anya-assistant` folder, find the file `.env.example`
2. Make a copy of it and rename the copy to exactly `.env` (no `.example`)
3. Open `.env` in Notepad
4. Replace each `paste_your_..._here` with your real key
5. Save and close

**Never share this `.env` file with anyone — it contains your private keys.**

---

## Part 6: (Optional) Connect Google Calendar

If you want Anya to read your calendar in the daily briefing:

1. Go to https://console.cloud.google.com
2. Create a new project (any name)
3. Search for "Google Calendar API" and click **Enable**
4. Go to **Credentials** → **Create Credentials** → **OAuth client ID**
5. Choose **Desktop app**, name it anything, click Create
6. Download the JSON file, rename it to `credentials.json`,
   put it in the `config/` folder
7. Run this once to authorize:
   ```
   cd src
   python calendar_integration.py
   ```
8. A browser window opens — log in and approve access
9. Done! Anya will now read today's events automatically.

(Skip this entirely if you don't want calendar integration — Anya works
fine without it.)

---

## Part 7: Run Anya!

In Command Prompt, inside the `anya-assistant\src` folder:

```
python main.py
```

You should hear Anya greet you with her voice. If wake word is set up,
just say **"Anya"** (or "computer" if you haven't trained the custom wake
word yet) followed by your question. If not, press Enter in the terminal
and speak.

To quit, say "exit" or press Ctrl+C in the terminal.

---

## Part 8: (Optional) Run Anya Automatically When Your Laptop Starts

1. Press `Win + R`, type `shell:startup`, press Enter — this opens your
   Startup folder
2. Create a new text file in that folder, name it `start_anya.bat`
3. Right-click it → Edit, and paste this (adjust the path to match yours):
   ```
   @echo off
   cd C:\Users\YourName\anya-assistant\src
   python main.py
   ```
4. Save. Now Anya will greet you every time you turn on your laptop.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| "No module named X" | Run `pip install -r requirements.txt` again inside the project folder |
| Microphone not detected | Check Windows Settings → Privacy & Security → Microphone → allow desktop apps |
| PyAudio install fails | Use `pipwin install pyaudio` (see Part 3) |
| Anya says API key invalid | Double check you copied the FULL key into `.env`, no extra spaces |
| No sound from Anya | Check Windows volume mixer; make sure Python isn't muted |
| Wake word doesn't trigger | Without a trained model, say "computer" instead of "Anya" until you complete the custom wake word step in Part 4 |

**Anya logs everything to `logs/anya.log`.** If something breaks, open that
file and look at the last few lines — it will usually tell you exactly
what went wrong in plain English.

---

## What Anya Can Do Right Now

- 🗣️ Greets you with weather + news + calendar when you start her
- 💬 Answers questions and chats naturally (powered by Claude)
- 💰 Tracks expenses/income by voice: *"I spent 500 on groceries"*,
  *"What's my balance this month?"*
- 🎙️ Wake-word activated (or push-to-talk if you skip that setup)
- 🔊 Speaks with a natural female voice

## What You Could Add Later

- Opening apps/websites by voice command
- Reading and replying to emails
- Smart home control
- Custom skills/plugins

Just ask and I can build any of these next.
