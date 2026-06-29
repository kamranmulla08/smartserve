"""
Anya AI Assistant - Voice Output Module
==========================================
Converts Anya's text replies into natural-sounding speech using
Microsoft Edge's free neural TTS (via edge-tts). Runs online but
needs no API key. Falls back to Windows' built-in voice if offline.
"""

import asyncio
import os
import tempfile
import uuid

import edge_tts
import pygame

from config import config
from logger import get_logger

log = get_logger(__name__)

# Initialize pygame mixer once (used to play generated speech audio)
pygame.mixer.init()


class VoiceOutput:
    def __init__(self):
        self.voice = config.TTS_VOICE
        self.rate = config.TTS_RATE
        self.pitch = config.TTS_PITCH
        self._fallback_engine = None  # lazy-loaded offline backup

    async def _generate_speech(self, text: str, out_path: str):
        """Generates an mp3 file from text using edge-tts (online neural voice)."""
        communicate = edge_tts.Communicate(
            text, self.voice, rate=self.rate, pitch=self.pitch
        )
        await communicate.save(out_path)

    def _speak_online(self, text: str) -> bool:
        """Tries the high-quality online voice. Returns True if it worked."""
        temp_path = os.path.join(
            tempfile.gettempdir(), f"anya_{uuid.uuid4().hex}.mp3"
        )
        try:
            asyncio.run(self._generate_speech(text, temp_path))

            pygame.mixer.music.load(temp_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)

            return True
        except Exception as e:
            log.warning(f"Online voice failed ({e}); falling back to offline voice.")
            return False
        finally:
            # Always clean up the temp audio file, even if playback failed
            try:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            except OSError:
                pass

    def _speak_offline_fallback(self, text: str):
        """
        Offline backup using Windows' built-in SAPI5 voice.
        Used only if there's no internet connection or edge-tts fails.
        Quality is more robotic, but it ALWAYS works - Anya never stays silent.
        """
        try:
            if self._fallback_engine is None:
                import pyttsx3
                self._fallback_engine = pyttsx3.init()
                # Try to select a female voice if the system has one
                voices = self._fallback_engine.getProperty("voices")
                for v in voices:
                    if "female" in v.name.lower() or "zira" in v.name.lower():
                        self._fallback_engine.setProperty("voice", v.id)
                        break

            self._fallback_engine.say(text)
            self._fallback_engine.runAndWait()
        except Exception as e:
            log.error(f"Offline voice fallback also failed: {e}")
            print(f"[Anya - voice unavailable] {text}")

    def speak(self, text: str):
        """
        Main entry point: speaks the given text out loud.
        Tries the natural online female voice first; silently falls back
        to an offline voice if there's no internet, so Anya never just
        crashes or goes silent because of a connection issue.
        """
        if not text or not text.strip():
            return

        log.info(f"Anya says: {text}")
        success = self._speak_online(text)
        if not success:
            self._speak_offline_fallback(text)


# Singleton instance used across the app
voice_output = VoiceOutput()
