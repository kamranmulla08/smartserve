"""
Anya AI Assistant - Brain Module
===================================
Sends user messages to Claude and gets back Anya's spoken-style replies.
Keeps a rolling conversation history so Anya remembers context within
a session (cleared when the app restarts, to keep things simple and private).
"""

import anthropic

from config import config
from logger import get_logger

log = get_logger(__name__)

MAX_HISTORY_MESSAGES = 20  # keeps last N messages so context doesn't grow forever


class AnyaBrain:
    def __init__(self):
        if not config.ANTHROPIC_API_KEY:
            raise RuntimeError("Cannot start AnyaBrain: ANTHROPIC_API_KEY is missing.")

        self.client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        self.history: list[dict] = []

    def think(self, user_message: str) -> str:
        """
        Sends user_message to Claude along with recent conversation history.
        Returns Anya's reply as plain text, ready to be spoken.
        On any failure, returns a graceful spoken-friendly error instead
        of crashing the whole assistant.
        """
        self.history.append({"role": "user", "content": user_message})
        self._trim_history()

        try:
            response = self.client.messages.create(
                model=config.CLAUDE_MODEL,
                max_tokens=config.MAX_TOKENS,
                system=config.SYSTEM_PROMPT,
                messages=self.history,
            )
            reply_text = "".join(
                block.text for block in response.content if block.type == "text"
            ).strip()

            self.history.append({"role": "assistant", "content": reply_text})
            return reply_text

        except anthropic.AuthenticationError:
            log.error("Claude API authentication failed - invalid API key.")
            return (
                "I can't think right now - my API key seems to be invalid. "
                "Please check the ANTHROPIC_API_KEY in your settings file."
            )
        except anthropic.RateLimitError:
            log.error("Claude API rate limit hit.")
            return "I'm a bit overloaded right now. Give me a moment and try again."
        except anthropic.APIConnectionError:
            log.error("Could not connect to Claude API - check internet connection.")
            return "I can't reach the internet right now, so I can't think clearly. Please check your connection."
        except Exception as e:
            log.error(f"Unexpected error from Claude API: {e}")
            return "Something went wrong on my end. I've logged the error for you to check."

    def _trim_history(self):
        """Keeps conversation history from growing indefinitely."""
        if len(self.history) > MAX_HISTORY_MESSAGES:
            self.history = self.history[-MAX_HISTORY_MESSAGES:]

    def reset_history(self):
        """Clears conversation memory (e.g. on app restart or user request)."""
        self.history = []
        log.info("Conversation history cleared.")


anya_brain = AnyaBrain()
