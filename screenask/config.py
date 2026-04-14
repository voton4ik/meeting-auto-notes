from __future__ import annotations

import argparse
import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(slots=True)
class AppConfig:
    openai_api_key: str
    hotkey: str
    notes_dir: str
    transcription_language: str | None
    prompt_template: str
    sample_rate: int
    channels: int
    min_record_seconds: float
    whisper_model: str
    summary_model: str


DEFAULT_PROMPT_TEMPLATE = """You are an assistant that turns meeting transcripts into structured notes.
Return markdown in Russian with exactly these sections:
## Резюме
- 3-5 complete sentences summarizing the meeting.

## Задачи
1. Numbered action items. For each item include:
   - Ответственный: <name or 'не указан'>
   - Дедлайн: <date or 'не указан'>

## Транскрипция
Include the full transcript text exactly as provided below.
"""


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="meeting-auto-notes",
        description="Record meeting audio via hotkey and generate markdown notes.",
    )
    parser.add_argument("--hotkey", help="Global hotkey to start/stop recording.")
    parser.add_argument("--notes-dir", help="Directory for output markdown files.")
    parser.add_argument(
        "--lang",
        dest="language",
        help="Whisper transcription language code, for example 'ru' or 'en'.",
    )
    parser.add_argument(
        "--prompt-file",
        help="Path to text file with a custom system prompt for GPT summary.",
    )
    parser.add_argument(
        "--sample-rate",
        type=int,
        help="Recording sample rate in Hz.",
    )
    parser.add_argument(
        "--min-seconds",
        type=float,
        help="Minimum recording duration in seconds.",
    )
    return parser


def load_config(argv: list[str] | None = None) -> AppConfig:
    load_dotenv()
    parser = _build_parser()
    args = parser.parse_args(argv)

    openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not openai_api_key:
        parser.error("OPENAI_API_KEY is required. Put it in .env or environment variables.")

    prompt_template = os.getenv("SUMMARY_SYSTEM_PROMPT", DEFAULT_PROMPT_TEMPLATE).strip()
    if args.prompt_file:
        with open(args.prompt_file, "r", encoding="utf-8") as fh:
            prompt_template = fh.read().strip()

    hotkey = args.hotkey or os.getenv("MEETING_HOTKEY", "ctrl+shift+r")
    notes_dir = args.notes_dir or os.getenv("NOTES_DIR", "./notes")
    language = args.language if args.language is not None else os.getenv("TRANSCRIPTION_LANGUAGE", "ru")
    language = language.strip() or None

    sample_rate = args.sample_rate or int(os.getenv("AUDIO_SAMPLE_RATE", "16000"))
    channels = int(os.getenv("AUDIO_CHANNELS", "1"))
    min_record_seconds = args.min_seconds or float(os.getenv("MIN_RECORD_SECONDS", "1.0"))
    whisper_model = os.getenv("WHISPER_MODEL", "whisper-1")
    summary_model = os.getenv("SUMMARY_MODEL", "gpt-4")

    return AppConfig(
        openai_api_key=openai_api_key,
        hotkey=hotkey,
        notes_dir=notes_dir,
        transcription_language=language,
        prompt_template=prompt_template,
        sample_rate=sample_rate,
        channels=channels,
        min_record_seconds=min_record_seconds,
        whisper_model=whisper_model,
        summary_model=summary_model,
    )

