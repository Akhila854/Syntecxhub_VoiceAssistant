"""
main.py
-------
Personal Voice Assistant — Entry Point

Modes:
    python main.py              → voice mode (microphone input, speech output)
    python main.py --text       → text mode (type commands, speech output)
    python main.py --text --silent  → text mode, no speech (useful for testing)

Commands (say or type):
    hello / hi                  → greeting
    what time is it             → current time
    what is today's date        → current date
    search for <query>          → Google search
    open notepad / calculator   → open Windows app
    weather in <city>           → current weather
    tell me a joke              → random joke
    help                        → list all commands
    goodbye                     → exit
"""

import sys
import os
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.command_handler import handle_command
from src.conversation_logger import ConversationLogger

LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")


def print_banner():
    print("\n" + "=" * 55)
    print("   PERSONAL VOICE ASSISTANT")
    print("   Syntecxhub AI Internship | Week 4, Project 1")
    print("=" * 55)
    print("\n  Available commands:")
    print("    hello / hi                 → greeting")
    print("    what time is it            → current time")
    print("    what is today's date       → current date")
    print("    search for <query>         → Google search")
    print("    open notepad               → open app")
    print("    weather in <city>          → weather")
    print("    tell me a joke             → random joke")
    print("    help                       → all commands")
    print("    goodbye                    → exit\n")


def run_voice_mode(tts, stt, logger):
    """Main loop for voice (microphone) input mode."""
    tts.speak("Hello! I'm your personal voice assistant. How can I help you?")

    while True:
        user_input = stt.listen()

        if user_input is None:
            tts.speak("I didn't catch that. Please try again.")
            continue

        result = handle_command(user_input)
        tts.speak(result.response)
        logger.log("voice", user_input, result.response, result.action_taken)

        if result.should_exit:
            break


def run_text_mode(tts, logger, silent: bool = False):
    """Main loop for text (keyboard) input mode."""
    if not silent:
        tts.speak("Hello! I'm your personal voice assistant. Running in text mode.")
    else:
        print("  Assistant: Hello! Running in silent text mode.")

    while True:
        try:
            user_input = input("\n  You > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n  Exiting.")
            break

        if not user_input:
            continue

        result = handle_command(user_input)

        if not silent:
            tts.speak(result.response)
        else:
            print(f"  Assistant: {result.response}")

        logger.log("text", user_input, result.response, result.action_taken)

        if result.should_exit:
            break


def main():
    print_banner()

    parser = argparse.ArgumentParser(description="Personal Voice Assistant")
    parser.add_argument("--text",   action="store_true", help="Use text input instead of voice")
    parser.add_argument("--silent", action="store_true", help="Disable text-to-speech output")
    parser.add_argument("--rate",   type=int, default=170, help="Speech rate (words per minute)")
    args = parser.parse_args()

    # Logger always runs
    logger = ConversationLogger(log_dir=LOG_DIR)
    print(f"  Conversation log: {logger.get_path()}\n")

    # TTS always initialised (even in silent mode — just not called)
    from src.speech_engine import TextToSpeech
    tts = TextToSpeech(rate=args.rate)

    if args.text:
        run_text_mode(tts, logger, silent=args.silent)
    else:
        from src.speech_engine import SpeechToText
        print("  Microphone mode active. Speak your command after 'Listening...'")
        print("  Tip: If mic isn't working, run with --text flag instead.\n")
        stt = SpeechToText()
        run_voice_mode(tts, stt, logger)

    print(f"\n  Session ended. Log saved to: {logger.get_path()}")


if __name__ == "__main__":
    main()
