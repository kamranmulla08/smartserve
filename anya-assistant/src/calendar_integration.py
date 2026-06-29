"""
Anya AI Assistant - Calendar Integration Module
==================================================
Connects to your Google Calendar to read today's events for the daily
briefing. Uses OAuth (one-time browser login) - Anya never sees your
Google password, only a token that lets her READ your calendar.

SETUP REQUIRED (one-time, see SETUP_GUIDE.md):
1. Create a Google Cloud project and enable the Calendar API
2. Download credentials.json and place it in the config/ folder
3. Run this file once directly to authorize (opens a browser login)
"""

import datetime
import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from logger import get_logger

log = get_logger(__name__)

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
CREDENTIALS_PATH = CONFIG_DIR / "credentials.json"
TOKEN_PATH = CONFIG_DIR / "token.json"


def _get_credentials():
    """Loads saved credentials, or runs the one-time browser login flow."""
    creds = None

    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                log.warning(f"Could not refresh Google token: {e}")
                creds = None

        if not creds:
            if not CREDENTIALS_PATH.exists():
                log.info(
                    "Google Calendar not set up: missing credentials.json in config/. "
                    "This is optional - see SETUP_GUIDE.md to enable it."
                )
                return None

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH), SCOPES
            )
            creds = flow.run_local_server(port=0)

        TOKEN_PATH.write_text(creds.to_json())

    return creds


def get_todays_events() -> list[dict] | None:
    """
    Returns a list of {"time": "...", "title": "..."} for today's events,
    or None if calendar isn't configured/connected (handled gracefully
    by daily_briefing.py - not an error, just a skipped feature).
    """
    creds = _get_credentials()
    if creds is None:
        return None

    try:
        service = build("calendar", "v3", credentials=creds)

        now = datetime.datetime.utcnow()
        start_of_day = now.replace(hour=0, minute=0, second=0).isoformat() + "Z"
        end_of_day = now.replace(hour=23, minute=59, second=59).isoformat() + "Z"

        events_result = service.events().list(
            calendarId="primary",
            timeMin=start_of_day,
            timeMax=end_of_day,
            singleEvents=True,
            orderBy="startTime",
        ).execute()

        events = events_result.get("items", [])
        results = []
        for event in events:
            start = event["start"].get("dateTime", event["start"].get("date"))
            try:
                time_str = datetime.datetime.fromisoformat(
                    start.replace("Z", "+00:00")
                ).strftime("%I:%M %p")
            except ValueError:
                time_str = "All day"

            results.append({
                "time": time_str,
                "title": event.get("summary", "Untitled event"),
            })

        return results

    except Exception as e:
        log.warning(f"Google Calendar API call failed (non-critical): {e}")
        return None


if __name__ == "__main__":
    # Run this file directly the FIRST time to do the one-time browser login.
    print("Starting Google Calendar authorization...")
    print("A browser window will open - please log in and grant calendar access.")
    creds = _get_credentials()
    if creds:
        print("✓ Success! Calendar is now connected. Token saved to config/token.json")
        events = get_todays_events()
        print(f"\nToday's events: {events}")
    else:
        print("✗ Setup incomplete. Make sure config/credentials.json exists.")
