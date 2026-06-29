"""
Anya AI Assistant - Configuration Module
==========================================
Loads and validates all settings from the .env file.
If something critical is missing, this module fails LOUDLY and CLEARLY
at startup, rather than crashing mysteriously later mid-conversation.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Project root (one level up from src/)
ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT_DIR / ".env"
LOGS_DIR = ROOT_DIR / "logs"
DATA_DIR = ROOT_DIR / "data"

# Make sure folders exist
LOGS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# Load environment variables from .env
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)
else:
    print("=" * 60)
    print("  SETUP NEEDED")
    print("=" * 60)
    print(f"No .env file found at: {ENV_PATH}")
    print("Please copy '.env.example' to '.env' and add your API keys.")
    print("=" * 60)
    sys.exit(1)


class Config:
    """Holds all configuration values, validated once at startup."""

    # --- Assistant identity ---
    ASSISTANT_NAME = "Anya"
    WAKE_WORD = "anya"  # lowercase, matches porcupine keyword

    # --- Required keys ---
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()

    # --- Optional keys (features auto-disable gracefully if missing) ---
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "").strip()
    NEWS_API_KEY = os.getenv("NEWS_API_KEY", "").strip()
    PORCUPINE_ACCESS_KEY = os.getenv("PORCUPINE_ACCESS_KEY", "").strip()
    WEATHER_CITY = os.getenv("WEATHER_CITY", "Pune").strip()

    # --- Wake word settings ---
    # Set this to "config/anya_windows.ppn" after training a custom "Anya"
    # wake word at https://console.picovoice.ai (see SETUP_GUIDE.md Part 4).
    # Leave as None to use "computer" as a temporary stand-in wake word.
    CUSTOM_WAKE_WORD_PATH = os.getenv("CUSTOM_WAKE_WORD_PATH", "").strip() or None
    TTS_VOICE = "en-US-AriaNeural"  # natural female voice (edge-tts)
    TTS_RATE = "+0%"
    TTS_PITCH = "+0Hz"

    # --- Claude model settings ---
    CLAUDE_MODEL = "claude-sonnet-4-6"
    MAX_TOKENS = 1024
    SYSTEM_PROMPT = (
        "You are Anya, a warm, witty, and highly capable personal AI assistant "
        "living on the user's Windows laptop. You speak naturally and concisely, "
        "since your replies are converted to speech - avoid long lists, markdown, "
        "or symbols that sound awkward out loud. Keep most replies to 1-3 sentences "
        "unless the user clearly wants detail. You are helpful, encouraging, and a "
        "little playful, like a sharp, supportive friend."
    )

    # --- Feature flags (auto-computed based on what keys are present) ---
    @staticmethod
    def _is_real_key(value: str) -> bool:
        """A key only counts as 'present' if it's non-empty and not a placeholder."""
        return bool(value) and "paste_your" not in value

    @classmethod
    def weather_enabled(cls) -> bool:
        return cls._is_real_key(cls.OPENWEATHER_API_KEY)

    @classmethod
    def news_enabled(cls) -> bool:
        return cls._is_real_key(cls.NEWS_API_KEY)

    @classmethod
    def wake_word_enabled(cls) -> bool:
        return cls._is_real_key(cls.PORCUPINE_ACCESS_KEY)

    @classmethod
    def validate(cls):
        """
        Checks required config at startup. Exits with a clear message
        if something critical is missing, instead of failing later.
        """
        errors = []
        warnings = []

        if not cls._is_real_key(cls.ANTHROPIC_API_KEY):
            errors.append(
                "ANTHROPIC_API_KEY is missing. Anya cannot think without it.\n"
                "   Get one at https://console.anthropic.com and add it to your .env file."
            )

        if not cls.wake_word_enabled():
            warnings.append(
                "PORCUPINE_ACCESS_KEY missing - wake word ('Anya') detection will be DISABLED.\n"
                "   You can still use push-to-talk mode. Get a free key at https://console.picovoice.ai"
            )

        if not cls.weather_enabled():
            warnings.append(
                "OPENWEATHER_API_KEY missing - weather briefing will be DISABLED."
            )

        if not cls.news_enabled():
            warnings.append(
                "NEWS_API_KEY missing - news briefing will be DISABLED."
            )

        if warnings:
            print("\n" + "=" * 60)
            print("  OPTIONAL FEATURES DISABLED (Anya will still run)")
            print("=" * 60)
            for w in warnings:
                print(f"⚠ {w}\n")

        if errors:
            print("\n" + "=" * 60)
            print("  CANNOT START - REQUIRED SETUP MISSING")
            print("=" * 60)
            for e in errors:
                print(f"✗ {e}\n")
            print("=" * 60)
            sys.exit(1)

        print("✓ Configuration validated successfully.\n")


config = Config()
