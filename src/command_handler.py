"""
command_handler.py
------------------
Maps recognized text commands to actions.

Pure Python — no speech/audio dependencies here.
This makes it fully testable without a microphone.

Supported commands:
    time / what time        → speak current time
    date / what date        → speak current date
    search <query>          → open Google search in browser
    open <app>              → open notepad, calculator, browser, explorer
    joke                    → tell a joke
    weather <city>          → fetch and speak weather (wttr.in, free, no API key)
    hello / hi              → greet user
    help / commands         → list available commands
    goodbye / exit / quit   → end session
"""

import webbrowser
import subprocess
import random
import requests
from datetime import datetime
from dataclasses import dataclass
from typing import Optional


@dataclass
class CommandResult:
    response: str          # text to speak back
    should_exit: bool = False
    action_taken: str = ""  # brief description for logging


JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the AI go to school? To improve its learning rate!",
    "I told my computer I needed a break. Now it won't stop sending me Kit-Kat ads.",
    "Why was the Python developer so calm? Because he never got into a pickle.",
    "What do you call a sleeping AI? Artificial Unintelligence.",
    "Why do Java developers wear glasses? Because they don't C sharp!",
]

WINDOWS_APPS = {
    "notepad":    "notepad.exe",
    "calculator": "calc.exe",
    "paint":      "mspaint.exe",
    "explorer":   "explorer.exe",
    "cmd":        "cmd.exe",
    "terminal":   "cmd.exe",
}


def handle_command(text: str) -> CommandResult:
    """
    Parse command text and return a CommandResult.

    Args:
        text: Lowercase, stripped command string from speech recognition

    Returns:
        CommandResult with response text and exit flag
    """
    text = text.lower().strip()

    # ── Exit ──────────────────────────────────────────────
    if any(w in text for w in ("goodbye", "bye", "exit", "quit", "stop", "shut down")):
        return CommandResult(
            response="Goodbye! Have a great day.",
            should_exit=True,
            action_taken="exit"
        )

    # ── Joke ──────────────────────────────────────────────
    if any(w in text for w in ("joke", "funny", "make me laugh", "tell me a joke")):
        joke = random.choice(JOKES)
        return CommandResult(
            response=joke,
            action_taken="joke"
        )

    # ── Greeting ─────────────────────────────────────────
    if any(w in text for w in ("hello", "hi", "hey", "good morning", "good evening")):
        hour = datetime.now().hour
        if hour < 12:
            greeting = "Good morning"
        elif hour < 17:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"
        return CommandResult(
            response=f"{greeting}! I'm your voice assistant. How can I help you?",
            action_taken="greeting"
        )

    # ── Time ──────────────────────────────────────────────
    if any(w in text for w in ("time", "what time", "current time")):
        now = datetime.now().strftime("%I:%M %p")
        return CommandResult(
            response=f"The current time is {now}.",
            action_taken="time"
        )

    # ── Date ──────────────────────────────────────────────
    if any(w in text for w in ("date", "what date", "today", "what day")):
        today = datetime.now().strftime("%A, %B %d, %Y")
        return CommandResult(
            response=f"Today is {today}.",
            action_taken="date"
        )

    # ── Weather ───────────────────────────────────────────
    if "weather" in text:
        city = extract_city(text)
        if city:
            weather = fetch_weather(city)
            return CommandResult(
                response=weather,
                action_taken=f"weather:{city}"
            )
        else:
            return CommandResult(
                response="Please say 'weather in' followed by a city name.",
                action_taken="weather_no_city"
            )

    # ── Search ────────────────────────────────────────────
    if "search" in text or "google" in text or "look up" in text:
        query = extract_search_query(text)
        if query:
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            try:
                webbrowser.open(url)
                return CommandResult(
                    response=f"Searching Google for {query}.",
                    action_taken=f"search:{query}"
                )
            except Exception:
                return CommandResult(
                    response="Sorry, I couldn't open the browser.",
                    action_taken="search_failed"
                )
        else:
            return CommandResult(
                response="What would you like me to search for?",
                action_taken="search_no_query"
            )

    # ── Open app ──────────────────────────────────────────
    if "open" in text or "launch" in text or "start" in text:
        app = extract_app(text)
        if app and app in WINDOWS_APPS:
            try:
                subprocess.Popen(WINDOWS_APPS[app])
                return CommandResult(
                    response=f"Opening {app}.",
                    action_taken=f"open:{app}"
                )
            except Exception:
                return CommandResult(
                    response=f"Sorry, I couldn't open {app}.",
                    action_taken=f"open_failed:{app}"
                )
        elif "browser" in text or "chrome" in text or "edge" in text:
            webbrowser.open("https://www.google.com")
            return CommandResult(
                response="Opening your default browser.",
                action_taken="open:browser"
            )
        else:
            apps_list = ", ".join(WINDOWS_APPS.keys()) + ", browser"
            return CommandResult(
                response=f"I can open: {apps_list}. Which one would you like?",
                action_taken="open_unknown"
            )

    # ── Help ──────────────────────────────────────────────
    if any(w in text for w in ("help", "commands", "what can you do", "capabilities")):
        help_text = (
            "Here's what I can do: "
            "Tell you the time or date. "
            "Search Google for anything. "
            "Open apps like notepad, calculator, or browser. "
            "Tell you the weather for any city. "
            "Tell you a joke. "
            "Just say goodbye when you want to stop."
        )
        return CommandResult(
            response=help_text,
            action_taken="help"
        )

    # ── Unknown ───────────────────────────────────────────
    return CommandResult(
        response="I didn't understand that. Say 'help' to hear what I can do.",
        action_taken="unknown"
    )


def extract_search_query(text: str) -> Optional[str]:
    """Extract search query from command text."""
    for prefix in ("search for", "search", "google", "look up"):
        if prefix in text:
            idx = text.find(prefix) + len(prefix)
            query = text[idx:].strip()
            if query:
                return query
    return None


def extract_app(text: str) -> Optional[str]:
    """Extract app name from open/launch/start command."""
    for trigger in ("open", "launch", "start"):
        if trigger in text:
            rest = text[text.find(trigger) + len(trigger):].strip()
            for app in WINDOWS_APPS:
                if app in rest:
                    return app
    return None


def extract_city(text: str) -> Optional[str]:
    """Extract city name from weather command."""
    for phrase in ("weather in", "weather for", "weather at", "weather"):
        if phrase in text:
            idx = text.find(phrase) + len(phrase)
            city = text[idx:].strip()
            if city:
                return city
    return None


def fetch_weather(city: str) -> str:
    """
    Fetch current weather using wttr.in (free, no API key needed).
    Returns a speakable weather string.
    """
    try:
        url = f"https://wttr.in/{city.replace(' ', '+')}?format=3"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            result = response.text.strip()
            # wttr.in format 3 returns: "City: ⛅ +22°C"
            # Clean up emoji for TTS
            import re
            result = re.sub(r'[^\x00-\x7F]+', '', result).strip()
            result = result.replace('  ', ' ').strip()
            return f"Weather in {result}" if result else f"Weather data unavailable for {city}."
        else:
            return f"Sorry, I couldn't get weather data for {city}."
    except requests.exceptions.ConnectionError:
        return f"No internet connection. Can't fetch weather for {city}."
    except requests.exceptions.Timeout:
        return f"Weather service timed out for {city}."
    except Exception:
        return f"Sorry, I couldn't get weather data for {city}."
