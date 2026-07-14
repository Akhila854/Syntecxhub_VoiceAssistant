"""
conversation_logger.py
-----------------------
Logs all voice assistant interactions to a timestamped CSV file.
"""

import csv
import os
from datetime import datetime


class ConversationLogger:
    def __init__(self, log_dir: str = "logs"):
        os.makedirs(log_dir, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_path = os.path.join(log_dir, f"conversation_{ts}.csv")
        self._write_header()

    def _write_header(self):
        with open(self.log_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "input_mode", "user_input", "assistant_response", "action"])

    def log(self, input_mode: str, user_input: str, response: str, action: str):
        with open(self.log_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime("%H:%M:%S"),
                input_mode,
                user_input,
                response,
                action
            ])

    def get_path(self) -> str:
        return self.log_path
