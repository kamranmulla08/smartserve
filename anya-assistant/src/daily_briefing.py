"""
Anya AI Assistant - Daily Briefing Module
============================================
Builds Anya's "good morning" greeting: time-aware greeting + weather +
top news + today's calendar events. Each data source fails independently -
if weather is down, you still get news and calendar, not a crash.
"""

import datetime

import requests

from config import config
from logger import get_logger

log = get_logger(__name__)


def _get_time_based_greeting() -> str:
    hour = datetime.datetime.now().hour
    if hour < 12:
        return "Good morning"
    elif hour < 17:
        return "Good afternoon"
    else:
        return "Good evening"


def _get_weather() -> str | None:
    """Returns a one-sentence weather summary, or None if unavailable."""
    if not config.weather_enabled():
        return None

    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": config.WEATHER_CITY,
            "appid": config.OPENWEATHER_API_KEY,
            "units": "metric",
        }
        resp = requests.get(url, params=params, timeout=5)
        resp.raise_for_status()
        data = resp.json()

        temp = round(data["main"]["temp"])
        feels_like = round(data["main"]["feels_like"])
        description = data["weather"][0]["description"]

        return (
            f"It's currently {temp} degrees in {config.WEATHER_CITY} and {description}, "
            f"feels like {feels_like}."
        )
    except requests.exceptions.RequestException as e:
        log.warning(f"Weather fetch failed (non-critical): {e}")
        return None
    except (KeyError, IndexError) as e:
        log.warning(f"Weather response format unexpected (non-critical): {e}")
        return None


def _get_news() -> str | None:
    """Returns a one-sentence top headline summary, or None if unavailable."""
    if not config.news_enabled():
        return None

    try:
        url = "https://newsapi.org/v2/top-headlines"
        params = {
            "country": "us",
            "category": "general",
            "pageSize": 3,
            "apiKey": config.NEWS_API_KEY,
        }
        resp = requests.get(url, params=params, timeout=5)
        resp.raise_for_status()
        data = resp.json()

        articles = data.get("articles", [])
        if not articles:
            return None

        headlines = [a["title"].split(" - ")[0] for a in articles[:3]]
        return "Here are today's top headlines: " + "; ".join(headlines) + "."

    except requests.exceptions.RequestException as e:
        log.warning(f"News fetch failed (non-critical): {e}")
        return None
    except (KeyError, IndexError) as e:
        log.warning(f"News response format unexpected (non-critical): {e}")
        return None


def _get_calendar_events() -> str | None:
    """
    Returns a summary of today's calendar events, or None if Google
    Calendar isn't connected. See calendar_setup.py for the one-time
    Google authorization step.
    """
    try:
        from calendar_integration import get_todays_events
        events = get_todays_events()

        if events is None:
            return None  # not connected yet, handled silently
        if len(events) == 0:
            return "You have no events on your calendar today."

        summaries = [f"{e['time']} - {e['title']}" for e in events[:5]]
        return "Today's schedule: " + "; ".join(summaries) + "."

    except ImportError:
        log.info("Calendar integration not set up yet (optional feature).")
        return None
    except Exception as e:
        log.warning(f"Calendar fetch failed (non-critical): {e}")
        return None


def build_daily_briefing(user_name: str = "") -> str:
    """
    Builds the full spoken greeting. Always returns SOMETHING reasonable,
    even if every single data source fails - Anya never goes silent
    just because the news API is down.
    """
    greeting = _get_time_based_greeting()
    name_part = f", {user_name}" if user_name else ""

    parts = [f"{greeting}{name_part}! I'm Anya, up and ready."]

    weather = _get_weather()
    if weather:
        parts.append(weather)

    calendar = _get_calendar_events()
    if calendar:
        parts.append(calendar)

    news = _get_news()
    if news:
        parts.append(news)

    if len(parts) == 1:
        # Every optional source failed or is disabled - still give a warm greeting
        parts.append("I don't have today's weather, news, or calendar set up yet, but I'm ready to help with anything.")

    return " ".join(parts)
