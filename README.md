# Meeting Auto-Notes

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![OpenAI](https://img.shields.io/badge/OpenAI-Whisper%20%2B%20GPT--4-black)](https://platform.openai.com/)

CLI-приложение для автоматического конспектирования встреч:
- глобальная горячая клавиша запускает/останавливает запись с микрофона;
- после остановки аудио транскрибируется через Whisper (`whisper-1`);
- GPT-4 формирует структурированный markdown-конспект;
- результат сохраняется в `./notes/YYYY-MM-DD_HH-MM_meeting.md`.

## ASCII-демонстрация

```text
$ python main.py
Meeting Auto-Notes CLI
Горячая клавиша: ctrl+shift+r
Статус: Ожидание... (Ctrl+C для выхода)

[START] Идёт запись...
[STOP] Обработка...
Готово. Файл сохранен: C:\project\notes\2026-04-16_19-42_meeting.md
Статус: Ожидание...
```

## Установка

1. Клонируйте проект:
   ```bash
   git clone https://github.com/<your-username>/meeting-auto-notes.git
   cd meeting-auto-notes
   ```
2. Создайте и активируйте виртуальное окружение:
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   # macOS/Linux
   source .venv/bin/activate
   ```
3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Создайте `.env`:
   ```bash
   cp .env.example .env
   ```
5. Заполните `OPENAI_API_KEY` в `.env`.

## Конфигурация

Поддерживаются `.env` и аргументы CLI:

- `OPENAI_API_KEY` — ключ OpenAI API (обязательно).
- `MEETING_HOTKEY` — горячая клавиша, например `ctrl+shift+r`.
- `NOTES_DIR` — папка сохранения заметок, по умолчанию `./notes`.
- `TRANSCRIPTION_LANGUAGE` — код языка для Whisper (`ru`, `en`, ...).
- `AUDIO_SAMPLE_RATE` — частота дискретизации (по умолчанию `16000`).
- `AUDIO_CHANNELS` — количество каналов (по умолчанию `1`).
- `MIN_RECORD_SECONDS` — минимальная длина записи в секундах.
- `WHISPER_MODEL` — модель для транскрипции (по умолчанию `whisper-1`).
- `SUMMARY_MODEL` — модель для конспекта (по умолчанию `gpt-4`).
- `SUMMARY_SYSTEM_PROMPT` — кастомный системный промпт для GPT.

CLI-аргументы:
- `--hotkey`
- `--notes-dir`
- `--lang`
- `--prompt-file`
- `--sample-rate`
- `--min-seconds`

## Использование

Запуск:

```bash
python main.py
```

Что происходит:
1. Статус `Ожидание...`.
2. Нажмите горячую клавишу -> старт записи (`Идёт запись...`).
3. Нажмите горячую клавишу повторно -> стоп и обработка (`Обработка...`).
4. Получите путь к готовому `.md` файлу в терминале.

### Пример выходного файла

```markdown
## Резюме
Команда обсудила релиз мобильного приложения, статус багфиксов и план тестирования.
Согласовали перенос релиза на пятницу из-за блокирующего дефекта в авторизации.
Определили владельцев задач и приоритеты на ближайший спринт.

## Задачи
1. Исправить баг авторизации на Android.
   - Ответственный: Иван
   - Дедлайн: 2026-04-18
2. Подготовить regression checklist.
   - Ответственный: не указан
   - Дедлайн: не указан

## Транскрипция
...полная расшифровка встречи...
```

## Архитектура

- `main.py` — точка входа.
- `screenask/cli.py` — event loop CLI и обработка горячей клавиши.
- `screenask/config.py` — загрузка `.env` и CLI-аргументов.
- `screenask/recorder.py` — запись с микрофона через `sounddevice`.
- `screenask/transcriber.py` — валидация аудио и вызов Whisper API.
- `screenask/summarizer.py` — генерация конспекта через GPT-4.
- `screenask/storage.py` — формирование имени файла и сохранение markdown.
- `screenask/hotkey.py` — регистрация глобальной горячей клавиши.

## Требования

- Python 3.10+
- ОС: Windows, macOS или Linux (с поддержкой глобальных hotkeys)
- Рабочий микрофон
- Доступ к OpenAI API

## Обработка ошибок

Приложение защищает основные edge-cases:
- пустая запись;
- слишком короткий фрагмент;
- почти беззвучный аудио-буфер;
- ошибки Whisper/GPT API;
- graceful shutdown при `Ctrl+C` (буфер и аудиопоток корректно закрываются).