# 🤖 Anya — Your Personal AI Voice Assistant

A JARVIS-style voice assistant for your Windows laptop, powered by Claude.
Greets you by voice when you start your laptop, answers questions, tracks
your expenses, and gives you a daily weather/news/calendar briefing.

## 👉 Start Here

Open **SETUP_GUIDE.md** and follow it step by step. It covers everything:
installing Python, getting API keys, and running Anya for the first time.

## Project Structure

```
anya-assistant/
├── SETUP_GUIDE.md         <- Start here for installation steps
├── requirements.txt       <- Python packages Anya needs
├── .env.example            <- Template for your API keys (copy to .env)
├── src/
│   ├── main.py             <- Run this file to start Anya
│   ├── config.py           <- Settings and API key management
│   ├── logger.py           <- Error/activity logging
│   ├── brain.py             <- Claude API - Anya's thinking
│   ├── voice_input.py       <- Microphone -> text
│   ├── voice_output.py      <- Text -> Anya's female voice
│   ├── wake_word.py         <- Listens for "Anya"
│   ├── daily_briefing.py    <- Morning greeting (weather/news/calendar)
│   ├── calendar_integration.py  <- Google Calendar connection
│   └── finance_tracker.py   <- Expense/income tracking by voice
├── config/                 <- Put credentials.json, anya_windows.ppn here
├── data/                   <- Anya's local database (auto-created)
└── logs/                   <- anya.log - check here if something breaks
```

## Quick Start (after setup)

```
cd src
python main.py
```

## Need Help?

If Anya throws an error, check `logs/anya.log` first — it logs exactly
what happened in plain English. Bring that log back to me (Claude) and
I'll help you fix it fast.
