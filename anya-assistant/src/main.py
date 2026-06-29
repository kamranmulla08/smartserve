"""
Anya AI Assistant - Main Application
=======================================
This is the entry point. Run this file to start Anya.

Flow:
  1. Validate configuration (fail clearly if API keys are missing)
  2. Speak the daily briefing greeting
  3. Loop: listen for wake word (or push-to-talk) -> listen for command
     -> send to Claude brain -> speak the reply
  4. Handle Ctrl+C and errors gracefully, always cleaning up resources
"""

import sys
import re

from config import config
from logger import get_logger
from voice_output import voice_output
from voice_input import voice_input
from brain import anya_brain
from daily_briefing import build_daily_briefing
from finance_tracker import finance_tracker

log = get_logger(__name__)

EXIT_PHRASES = {"exit", "quit", "goodbye anya", "stop listening", "shut down"}


def handle_finance_commands(text: str) -> str | None:
    """
    Checks if the user's command is a finance-tracking command.
    Returns a reply string if it matched, or None if it's not a finance command
    (in which case main loop sends it to Claude instead).
    """
    lowered = text.lower()

    # "log an expense of 500 for groceries" / "I spent 500 on groceries"
    expense_match = re.search(
        r"(?:expense of|spent|spend)\s+(\d+(?:\.\d+)?)\s*(?:rupees|rs|dollars|\$)?\s*(?:on|for)?\s*(.*)",
        lowered,
    )
    if expense_match and ("expense" in lowered or "spent" in lowered or "spend" in lowered):
        amount = float(expense_match.group(1))
        category = expense_match.group(2).strip() or "general"
        return finance_tracker.add_expense(amount, category)

    # "I earned 2000 from freelance work" / "log income of 2000"
    income_match = re.search(
        r"(?:income of|earned|earn|made)\s+(\d+(?:\.\d+)?)\s*(?:rupees|rs|dollars|\$)?\s*(?:from|for)?\s*(.*)",
        lowered,
    )
    if income_match and ("income" in lowered or "earned" in lowered or "earn" in lowered or "made" in lowered):
        amount = float(income_match.group(1))
        category = income_match.group(2).strip() or "general"
        return finance_tracker.add_income(amount, category)

    # "what's my balance" / "summary for this month"
    if "balance" in lowered or "summary" in lowered:
        if "today" in lowered:
            return finance_tracker.get_summary("today")
        elif "week" in lowered:
            return finance_tracker.get_summary("week")
        else:
            return finance_tracker.get_summary("month")

    return None


def process_command(text: str) -> bool:
    """
    Processes one recognized command. Returns False if the user wants
    to exit, True otherwise.
    """
    if not text:
        return True

    if text.lower().strip() in EXIT_PHRASES:
        voice_output.speak("Goodbye! Talk to you soon.")
        return False

    # First check if it's a finance command (handled locally, no API call needed)
    finance_reply = handle_finance_commands(text)
    if finance_reply:
        voice_output.speak(finance_reply)
        return True

    # Otherwise, send to Claude for a general response
    reply = anya_brain.think(text)
    voice_output.speak(reply)
    return True


def run_push_to_talk_mode():
    """
    Fallback mode when wake word detection isn't set up: press Enter
    in the terminal to start listening for a command.
    """
    log.info("=" * 60)
    log.info("  PUSH-TO-TALK MODE (press Enter, then speak)")
    log.info("  Type 'exit' and press Enter to quit.")
    log.info("=" * 60)

    while True:
        try:
            user_input = input("\n[Press Enter to talk, or type a message] > ").strip()

            if user_input.lower() in EXIT_PHRASES:
                voice_output.speak("Goodbye! Talk to you soon.")
                break

            if user_input:
                # Typed input - skip voice recognition
                should_continue = process_command(user_input)
            else:
                # Empty input - listen via microphone
                heard_text = voice_input.listen_once()
                should_continue = process_command(heard_text) if heard_text else True

            if not should_continue:
                break

        except KeyboardInterrupt:
            print()
            voice_output.speak("Goodbye!")
            break


def run_wake_word_mode():
    """
    Main mode: continuously listens for the wake word "Anya" in the
    background, then activates full listening once heard.
    """
    from wake_word import wake_word_detector

    try:
        wake_word_detector.start()
    except Exception as e:
        log.error(f"Wake word mode failed to start: {e}")
        log.info("Falling back to push-to-talk mode instead.")
        run_push_to_talk_mode()
        return

    log.info("=" * 60)
    log.info(f"  Say \"{config.WAKE_WORD.title()}\" to activate, or Ctrl+C to quit.")
    log.info("=" * 60)

    try:
        while True:
            if wake_word_detector.listen_for_wake_word():
                voice_output.speak("Yes?")
                heard_text = voice_input.listen_once()
                if heard_text:
                    should_continue = process_command(heard_text)
                    if not should_continue:
                        break
    except KeyboardInterrupt:
        print()
        voice_output.speak("Goodbye!")
    finally:
        wake_word_detector.stop()


def main():
    print("\n" + "=" * 60)
    print(f"  {config.ASSISTANT_NAME.upper()} AI ASSISTANT - STARTING UP")
    print("=" * 60 + "\n")

    # Step 1: Validate config - exits cleanly if required keys are missing
    config.validate()

    # Step 2: Speak the daily briefing
    try:
        briefing = build_daily_briefing()
        voice_output.speak(briefing)
    except Exception as e:
        log.error(f"Daily briefing failed unexpectedly: {e}")
        voice_output.speak("Good day! I'm Anya, ready to help, though my briefing hit a snag.")

    # Step 3: Choose listening mode based on what's configured
    if config.wake_word_enabled():
        run_wake_word_mode()
    else:
        log.info("Wake word not configured - using push-to-talk mode.")
        run_push_to_talk_mode()

    print("\nAnya has shut down. See you next time!\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log.critical(f"Fatal unhandled error: {e}", exc_info=True)
        print(f"\n❌ Anya crashed unexpectedly: {e}")
        print("Check logs/anya.log for full details.")
        sys.exit(1)
