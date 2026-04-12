from __future__ import annotations

import threading
from pathlib import Path

import keyboard
from openai import OpenAI

from screenask.config import load_config
from screenask.hotkey import start_hotkey_listener
from screenask.recorder import AudioRecorder
from screenask.storage import build_notes_path, save_markdown
from screenask.summarizer import generate_meeting_notes
from screenask.transcriber import transcribe_recording, validate_recording


def _beep() -> None:
    print("\a", end="", flush=True)


def main(argv: list[str] | None = None) -> int:
    config = load_config(argv)
    client = OpenAI(api_key=config.openai_api_key)
    recorder = AudioRecorder(sample_rate=config.sample_rate, channels=config.channels)
    state_lock = threading.Lock()

    print("Meeting Auto-Notes CLI")
    print(f"Горячая клавиша: {config.hotkey}")
    print("Статус: Ожидание... (Ctrl+C для выхода)")

    def handle_hotkey() -> None:
        with state_lock:
            if not recorder.is_recording:
                try:
                    recorder.start()
                except Exception as exc:  # pragma: no cover
                    print(f"\nНе удалось начать запись: {exc}")
                    print("Статус: Ожидание...")
                    return
                _beep()
                print("\n[START] Идёт запись...")
                return

            started_at = recorder.started_at
            try:
                recording = recorder.stop()
            except Exception as exc:
                print(f"\nНе удалось остановить запись: {exc}")
                print("Статус: Ожидание...")
                return

        _beep()
        print("\n[STOP] Обработка...")

        try:
            validate_recording(recording, config.min_record_seconds)
            transcript = transcribe_recording(
                client=client,
                recording=recording,
                model=config.whisper_model,
                language=config.transcription_language,
            )
            notes_md = generate_meeting_notes(
                client=client,
                transcript=transcript,
                system_prompt=config.prompt_template,
                model=config.summary_model,
            )

            notes_path = build_notes_path(
                notes_dir=config.notes_dir,
                started_at=started_at or recording.started_at,
            )
            resolved = save_markdown(notes_path, notes_md)
            print(f"Готово. Файл сохранен: {resolved}")
        except ValueError as exc:
            print(f"Ошибка данных: {exc}")
        except Exception as exc:  # pragma: no cover
            print(f"Ошибка обработки: {exc}")
        finally:
            print("Статус: Ожидание...")

    start_hotkey_listener(handle_hotkey, config.hotkey)

    try:
        keyboard.wait()
    except KeyboardInterrupt:
        print("\nОстановка приложения...")
    finally:
        recorder.abort()
        print("Буфер записи очищен. До встречи!")
    return 0

