from __future__ import annotations

import shutil
import subprocess
from typing import Callable

SUPPORTED_MODELS = (
    {
        "id": "gemma3:27b",
        "name": "Gemma 3 27B",
        "description": "🏆 Best Quality • Slowest",
    },
    {
        "id": "gemma3:12b",
        "name": "Gemma 3 12B",
        "description": "⭐ Recommended • Best Balance",
    },
    {
        "id": "qwen2.5vl:7b",
        "name": "Qwen2.5 VL 7B",
        "description": "⚡ Fastest • Lower Accuracy",
    },
)


class OllamaService:
    """Utility functions for interacting with the local Ollama installation."""

    @staticmethod
    def is_installed() -> bool:
        """Return True if the Ollama executable is available."""
        return shutil.which("ollama") is not None

    # --------------------------------------------------

    @staticmethod
    def _run_command(*args: str, timeout: int = 10) -> subprocess.CompletedProcess[str] | None:
        """Execute an Ollama command and return the completed process."""
        if not OllamaService.is_installed():
            return None

        try:
            return subprocess.run(
                ["ollama", *args],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
        except (OSError, subprocess.SubprocessError):
            return None

    # --------------------------------------------------

    @staticmethod
    def is_running() -> bool:
        """Return True if the Ollama server is responding."""
        result = OllamaService._run_command("list", timeout=5)
        return result is not None and result.returncode == 0

    # --------------------------------------------------

    @staticmethod
    def installed_models() -> list[str]:
        """Return all locally installed model names."""
        result = OllamaService._run_command("list")

        if result is None or result.returncode != 0:
            return []

        models: list[str] = []

        for line in result.stdout.splitlines()[1:]:
            parts = line.strip().split()

            if parts:
                models.append(parts[0])

        return models

    # --------------------------------------------------

    @staticmethod
    def default_model() -> str | None:
        """Return the first installed model, if any."""
        models = OllamaService.installed_models()
        return models[0] if models else None

    # --------------------------------------------------

    @staticmethod
    def supported_models() -> list[dict]:
        """Return supported models with installation status."""
        installed = set(OllamaService.installed_models())

        return [
            {
                **model,
                "installed": model["id"] in installed,
            }
            for model in SUPPORTED_MODELS
        ]

    # --------------------------------------------------

    @staticmethod
    def install_model(
        model_name: str,
        callback: Callable[[str], None] | None = None,
    ) -> bool:
        """Download a model using `ollama pull`."""

        try:
            process = subprocess.Popen(
                ["ollama", "pull", model_name],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
            )
        except OSError:
            return False

        if callback and process.stdout is not None:
            for line in process.stdout:
                callback(line.rstrip())

        process.wait()

        return process.returncode == 0