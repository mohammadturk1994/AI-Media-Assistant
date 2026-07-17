from __future__ import annotations

from datetime import datetime
from enum import Enum


class LogLevel(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    DEBUG = "DEBUG"


class Logger:

    def __init__(self):

        self._listeners = []

    def subscribe(self, callback):

        if callback not in self._listeners:
            self._listeners.append(callback)

    def unsubscribe(self, callback):

        if callback in self._listeners:
            self._listeners.remove(callback)

    def log(
        self,
        level: LogLevel,
        message: str,
    ):

        timestamp = datetime.now().strftime("%H:%M:%S")

        text = f"[{timestamp}] [{level.value}] {message}"

        print(text)

        for callback in list(self._listeners):

            try:
                callback(level, text)

            except Exception:
                pass

    def info(self, message: str):
        self.log(LogLevel.INFO, message)

    def warning(self, message: str):
        self.log(LogLevel.WARNING, message)

    def error(self, message: str):
        self.log(LogLevel.ERROR, message)

    def debug(self, message: str):
        self.log(LogLevel.DEBUG, message)


logger = Logger()