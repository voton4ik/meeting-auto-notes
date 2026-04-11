from __future__ import annotations

from io import BytesIO

import numpy as np
import soundfile as sf
from openai import OpenAI

from screenask.recorder import RecordingResult


def _to_wav_buffer(recording: RecordingResult) -> BytesIO:
    buffer = BytesIO()
    sf.write(
        file=buffer,
        data=recording.audio,
        samplerate=recording.sample_rate,
        format="WAV",
    )
    buffer.seek(0)
    buffer.name = "meeting.wav"
    return buffer


def validate_recording(recording: RecordingResult, min_seconds: float) -> None:
    if recording.audio.size == 0:
        raise ValueError("Запись пуста. Нажмите горячую клавишу и говорите в микрофон.")

    if not np.any(np.abs(recording.audio) > 1e-4):
        raise ValueError("Запись почти беззвучна. Проверьте микрофон и попробуйте снова.")

    if recording.duration_seconds < min_seconds:
        raise ValueError(
            f"Запись слишком короткая ({recording.duration_seconds:.2f} сек). "
            f"Минимум: {min_seconds:.2f} сек."
        )


def transcribe_recording(
    client: OpenAI,
    recording: RecordingResult,
    model: str,
    language: str | None,
) -> str:
    wav_buffer = _to_wav_buffer(recording)

    response = client.audio.transcriptions.create(
        model=model,
        file=wav_buffer,
        language=language,
    )
    text = (response.text or "").strip()
    if not text:
        raise ValueError("Whisper вернул пустую транскрипцию.")
    return text

