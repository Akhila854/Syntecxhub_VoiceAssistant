"""
speech_engine.py
----------------
Handles speech-to-text and text-to-speech.

SpeechToText: Uses Google's free speech recognition via the
              SpeechRecognition library (requires internet).
              Falls back to microphone input via PyAudio.

TextToSpeech: Uses pyttsx3 (offline, no API key, Windows SAPI5 voice).
"""

import pyttsx3
import speech_recognition as sr
from typing import Optional


class TextToSpeech:
    """
    Offline text-to-speech using pyttsx3 (Windows SAPI5).
    No internet needed, no API key needed.
    """

    def __init__(self, rate: int = 170, volume: float = 0.9):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', rate)      # words per minute
        self.engine.setProperty('volume', volume)  # 0.0 to 1.0

        # Use first available voice (usually female on Windows)
        voices = self.engine.getProperty('voices')
        if voices:
            self.engine.setProperty('voice', voices[0].id)

    def speak(self, text: str):
        """Convert text to speech and play it."""
        print(f"  Assistant: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def set_rate(self, rate: int):
        self.engine.setProperty('rate', rate)

    def set_voice(self, index: int):
        voices = self.engine.getProperty('voices')
        if index < len(voices):
            self.engine.setProperty('voice', voices[index].id)


class SpeechToText:
    """
    Speech recognition using Google's free web API via SpeechRecognition library.
    Requires internet connection and a microphone (PyAudio).
    """

    def __init__(self, timeout: int = 5, phrase_limit: int = 10):
        self.recognizer = sr.Recognizer()
        self.timeout = timeout
        self.phrase_limit = phrase_limit

        # Calibrate for ambient noise on init
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8

    def listen(self) -> Optional[str]:
        """
        Listen from microphone and return recognized text.

        Returns:
            Recognized text string (lowercase), or None if recognition failed.
        """
        with sr.Microphone() as source:
            print("\n  Listening... (speak now)")
            try:
                # Brief calibration for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = self.recognizer.listen(
                    source,
                    timeout=self.timeout,
                    phrase_time_limit=self.phrase_limit
                )
            except sr.WaitTimeoutError:
                print("  No speech detected.")
                return None

        try:
            text = self.recognizer.recognize_google(audio)
            print(f"  You said: {text}")
            return text.lower().strip()
        except sr.UnknownValueError:
            print("  Couldn't understand audio.")
            return None
        except sr.RequestError as e:
            print(f"  Speech service error: {e}")
            return None
