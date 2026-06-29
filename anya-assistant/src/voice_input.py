"""
Anya AI Assistant - Voice Input Module
=========================================
Listens through your microphone and converts speech to text using
Google's free speech recognition API (via SpeechRecognition library).
"""

import speech_recognition as sr

from logger import get_logger

log = get_logger(__name__)


class VoiceInput:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self._calibrated = False

    def _ensure_microphone(self):
        """Lazily opens the microphone and calibrates for background noise."""
        if self.microphone is None:
            try:
                self.microphone = sr.Microphone()
                with self.microphone as source:
                    log.info("🎙️  Calibrating microphone for background noise...")
                    self.recognizer.adjust_for_ambient_noise(source, duration=1.5)
                self._calibrated = True
            except OSError as e:
                log.error(f"No microphone found or accessible: {e}")
                raise RuntimeError(
                    "Could not access a microphone. Please check that a microphone "
                    "is connected and that Windows microphone permissions are enabled "
                    "(Settings > Privacy & Security > Microphone)."
                )

    def listen_once(self, timeout: int = 6, phrase_time_limit: int = 15) -> str | None:
        """
        Listens for a single command and returns the recognized text,
        or None if nothing was understood (never raises on a quiet room
        or mumbled speech - those are expected, not bugs).
        """
        self._ensure_microphone()

        try:
            with self.microphone as source:
                log.info("👂 Listening...")
                audio = self.recognizer.listen(
                    source, timeout=timeout, phrase_time_limit=phrase_time_limit
                )

            text = self.recognizer.recognize_google(audio)
            log.info(f"Heard: \"{text}\"")
            return text

        except sr.WaitTimeoutError:
            log.info("No speech detected (timed out). That's OK.")
            return None
        except sr.UnknownValueError:
            log.info("Heard something, but couldn't understand it clearly.")
            return None
        except sr.RequestError as e:
            log.error(f"Speech recognition service error: {e}")
            return None
        except Exception as e:
            log.error(f"Unexpected error during listening: {e}")
            return None


# Singleton instance used across the app
voice_input = VoiceInput()
