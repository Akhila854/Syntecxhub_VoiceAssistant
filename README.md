# Personal Voice Assistant

A Python voice assistant that understands spoken commands and responds with text-to-speech. Works fully offline for speech output (pyttsx3) and uses Google's free speech recognition API for voice input.

Built as part of the **Syntecxhub AI Internship Program – Week 4, Project 1**.

---

## What It Does

- Listens to your voice via microphone and converts speech to text
- Maps commands to actions using a rule-based command handler
- Responds with natural text-to-speech (no internet needed for output)
- Logs all conversations to a timestamped CSV file
- Also supports text (keyboard) input mode — no microphone needed

---

## Supported Commands

| Say / Type | Action |
|---|---|
| `hello` / `hi` | Time-aware greeting |
| `what time is it` | Speaks current time |
| `what is today's date` | Speaks today's date |
| `search for <query>` | Opens Google in browser |
| `open notepad` / `open calculator` | Opens Windows app |
| `weather in <city>` | Fetches and speaks current weather |
| `tell me a joke` | Random programming/AI joke |
| `help` | Lists all commands |
| `goodbye` / `exit` | Ends session |

---

## Project Structure

```
Syntecxhub_VoiceAssistant/
├── main.py                        # Entry point
├── src/
│   ├── command_handler.py         # Command parsing and action logic
│   ├── speech_engine.py           # Text-to-speech + Speech-to-text
│   └── conversation_logger.py     # CSV conversation logging
├── tests/
│   └── test_command_handler.py    # 30 unit tests (no mic needed)
├── logs/                          # Auto-generated conversation CSVs
└── README.md
```

---

## How to Run

```bash
pip install SpeechRecognition pyttsx3 requests pytest pyaudio

# Voice mode (microphone + speakers)
python main.py

# Text mode (type commands, hear responses)
python main.py --text

# Silent text mode (no speech output — good for testing)
python main.py --text --silent

# Adjust speech speed
python main.py --rate 150
```

**Run tests (no microphone needed):**
```bash
python -m pytest tests/ -v
```

---

## Architecture

```
Microphone → SpeechToText (Google API) → command_handler → TextToSpeech (pyttsx3)
                                               ↓
                                       ConversationLogger (CSV)
```

The command handler is completely decoupled from audio — it takes a plain text string and returns a response string. This makes it fully testable without hardware.

---

## Tech Stack

- Python 3.x
- `SpeechRecognition` — speech-to-text via Google's free API
- `pyttsx3` — offline text-to-speech (Windows SAPI5)
- `PyAudio` — microphone access
- `requests` — weather data from wttr.in (free, no API key)
- `pytest` — 30 unit tests
- `webbrowser` + `subprocess` — app/browser control (standard library)

---

*Part of Syntecxhub AI Internship Program – Week 4*
