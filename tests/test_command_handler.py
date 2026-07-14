"""
test_command_handler.py
-----------------------
Unit tests for the command handler.

All tests run without a microphone or speaker —
the command_handler module is pure logic with no audio dependencies.
"""

import sys
import os
import pytest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.command_handler import (
    handle_command, extract_search_query, extract_app,
    extract_city, CommandResult, JOKES, WINDOWS_APPS
)


# ── Exit commands ────────────────────────────────────────────

def test_goodbye_exits():
    result = handle_command("goodbye")
    assert result.should_exit is True

def test_exit_exits():
    result = handle_command("exit")
    assert result.should_exit is True

def test_quit_exits():
    result = handle_command("quit")
    assert result.should_exit is True


# ── Greeting ─────────────────────────────────────────────────

def test_hello_responds():
    result = handle_command("hello")
    assert result.should_exit is False
    assert "morning" in result.response.lower() or \
           "afternoon" in result.response.lower() or \
           "evening" in result.response.lower()

def test_hi_responds():
    result = handle_command("hi there")
    assert result.action_taken == "greeting"


# ── Time and date ────────────────────────────────────────────

def test_time_command():
    result = handle_command("what time is it")
    assert "time" in result.response.lower() or ":" in result.response
    assert result.action_taken == "time"

def test_date_command():
    result = handle_command("what is today's date")
    assert result.action_taken == "date"
    assert result.should_exit is False

def test_today_command():
    result = handle_command("today")
    assert result.action_taken == "date"


# ── Joke ─────────────────────────────────────────────────────

def test_joke_command():
    result = handle_command("tell me a joke")
    assert result.action_taken == "joke"
    assert result.response in JOKES

def test_funny_command():
    result = handle_command("say something funny")
    assert result.action_taken == "joke"


# ── Help ─────────────────────────────────────────────────────

def test_help_command():
    result = handle_command("help")
    assert result.action_taken == "help"
    assert "search" in result.response.lower()

def test_commands_command():
    result = handle_command("what can you do")
    assert result.action_taken == "help"


# ── Search ───────────────────────────────────────────────────

def test_extract_search_query_basic():
    query = extract_search_query("search for python tutorials")
    assert query == "python tutorials"

def test_extract_search_query_google():
    query = extract_search_query("google machine learning")
    assert "machine learning" in query

def test_search_command_opens_browser():
    with patch("src.command_handler.webbrowser.open") as mock_open:
        result = handle_command("search for deep learning")
        mock_open.assert_called_once()
        assert result.action_taken.startswith("search:")

def test_search_no_query():
    result = handle_command("search")
    assert result.action_taken == "search_no_query"


# ── App opening ──────────────────────────────────────────────

def test_extract_app_notepad():
    app = extract_app("open notepad")
    assert app == "notepad"

def test_extract_app_calculator():
    app = extract_app("launch calculator")
    assert app == "calculator"

def test_open_app_command():
    with patch("src.command_handler.subprocess.Popen") as mock_popen:
        result = handle_command("open notepad")
        mock_popen.assert_called_once()
        assert "notepad" in result.action_taken

def test_open_browser():
    with patch("src.command_handler.webbrowser.open") as mock_open:
        result = handle_command("open browser")
        mock_open.assert_called_once()
        assert "browser" in result.action_taken

def test_open_unknown_app():
    result = handle_command("open photoshop")
    assert result.action_taken == "open_unknown"


# ── Weather ──────────────────────────────────────────────────

def test_extract_city_basic():
    city = extract_city("weather in bangalore")
    assert city == "bangalore"

def test_extract_city_for():
    city = extract_city("weather for seoul")
    assert city == "seoul"

def test_weather_no_city():
    result = handle_command("weather")
    assert result.action_taken == "weather_no_city"

def test_weather_with_city_no_internet():
    with patch("src.command_handler.requests.get") as mock_get:
        mock_get.side_effect = Exception("no connection")
        result = handle_command("weather in bangalore")
        assert "bangalore" in result.response.lower() or "weather" in result.response.lower()


# ── Unknown command ──────────────────────────────────────────

def test_unknown_command():
    result = handle_command("flibbertigibbet")
    assert result.action_taken == "unknown"
    assert result.should_exit is False

def test_empty_command():
    result = handle_command("")
    assert result.action_taken == "unknown"


# ── Return types ─────────────────────────────────────────────

def test_result_is_command_result_type():
    result = handle_command("hello")
    assert isinstance(result, CommandResult)

def test_result_response_always_string():
    for cmd in ["hello", "time", "date", "help", "joke", "unknown xyz"]:
        result = handle_command(cmd)
        assert isinstance(result.response, str)
        assert len(result.response) > 0

def test_windows_apps_dict_has_expected_apps():
    for app in ["notepad", "calculator", "explorer"]:
        assert app in WINDOWS_APPS
