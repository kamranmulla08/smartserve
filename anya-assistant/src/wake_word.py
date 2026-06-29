"""
Anya AI Assistant - Wake Word Module
=======================================
Continuously listens in the background for the wake word "Anya" using
Porcupine (offline, low-CPU wake word engine). Only after hearing the
wake word does Anya start actively listening for a full command -
this protects your privacy (no audio is sent anywhere until activated)
and saves battery/CPU compared to always-on cloud listening.

If no Porcupine key is configured, this module is skipped and the app
falls back to push-to-talk mode automatically (see main.py).
"""

import struct

import pvporcupine
import pyaudio

from config import config
from logger import get_logger

log = get_logger(__name__)


class WakeWordDetector:
    def __init__(self):
        self.porcupine = None
        self.audio_stream = None
        self.pa = None

    def start(self):
        """Initializes the wake word engine and microphone stream."""
        if not config.wake_word_enabled():
            raise RuntimeError("Wake word detection is disabled (no Porcupine key).")

        try:
            # Built-in keyword closest to "Anya" sound-wise is not available
            # by default in Porcupine's free built-ins, so we use a custom
            # keyword path if provided, otherwise fall back to "computer"
            # as a stand-in until a custom "Anya" model is trained.
            # See setup guide for instructions to generate a real "Anya" model.
            if config.CUSTOM_WAKE_WORD_PATH:
                self.porcupine = pvporcupine.create(
                    access_key=config.PORCUPINE_ACCESS_KEY,
                    keyword_paths=[config.CUSTOM_WAKE_WORD_PATH],
                )
            else:
                self.porcupine = pvporcupine.create(
                    access_key=config.PORCUPINE_ACCESS_KEY,
                    keywords=["computer"],  # temporary stand-in, see setup guide
                )
                log.warning(
                    "Using 'computer' as a temporary wake word stand-in. "
                    "Follow the setup guide to create a custom 'Anya' wake "
                    "word model at https://console.picovoice.ai for the real thing."
                )

            self.pa = pyaudio.PyAudio()
            self.audio_stream = self.pa.open(
                rate=self.porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=self.porcupine.frame_length,
            )
            log.info("✓ Wake word engine started. Say the wake word to activate Anya.")

        except Exception as e:
            log.error(f"Failed to start wake word engine: {e}")
            self.stop()
            raise

    def listen_for_wake_word(self) -> bool:
        """
        Blocks until the wake word is heard once, then returns True.
        Designed to be called in a loop from main.py.
        """
        if self.porcupine is None or self.audio_stream is None:
            raise RuntimeError("Wake word engine not started. Call start() first.")

        try:
            pcm = self.audio_stream.read(
                self.porcupine.frame_length, exception_on_overflow=False
            )
            pcm = struct.unpack_from("h" * self.porcupine.frame_length, pcm)
            result = self.porcupine.process(pcm)
            return result >= 0
        except Exception as e:
            log.error(f"Error during wake word listening: {e}")
            return False

    def stop(self):
        """Cleans up audio resources. Always call this on shutdown."""
        try:
            if self.audio_stream is not None:
                self.audio_stream.close()
            if self.pa is not None:
                self.pa.terminate()
            if self.porcupine is not None:
                self.porcupine.delete()
        except Exception as e:
            log.warning(f"Error during wake word cleanup (non-critical): {e}")


wake_word_detector = WakeWordDetector()
