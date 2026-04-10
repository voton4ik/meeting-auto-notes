from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from threading import Lock

import numpy as np
import sounddevice as sd


@dataclass(slots=True)
class RecordingResult:
    started_at: datetime
    sample_rate: int
    channels: int
    audio: np.ndarray

    @property
    def duration_seconds(self) -> float:
        if self.sample_rate <= 0:
            return 0.0
        return float(len(self.audio)) / float(self.sample_rate)


@dataclass(slots=True)
class AudioRecorder:
    sample_rate: int
    channels: int
    _stream: sd.InputStream | None = None
    _chunks: list[np.ndarray] = field(default_factory=list)
    _lock: Lock = field(default_factory=Lock)
    _started_at: datetime | None = None

    @property
    def is_recording(self) -> bool:
        return self._stream is not None

    @property
    def started_at(self) -> datetime | None:
        return self._started_at

    def start(self) -> datetime:
        with self._lock:
            if self._stream is not None:
                raise RuntimeError("Recording is already running.")
            self._chunks.clear()
            self._started_at = datetime.now()
            self._stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype="float32",
                callback=self._on_audio,
            )
            self._stream.start()
            return self._started_at

    def stop(self) -> RecordingResult:
        with self._lock:
            if self._stream is None or self._started_at is None:
                raise RuntimeError("Recording has not started.")
            stream = self._stream
            self._stream = None
            started_at = self._started_at
            self._started_at = None

        stream.stop()
        stream.close()

        with self._lock:
            chunks = self._chunks
            self._chunks = []

        if not chunks:
            audio = np.empty((0, self.channels), dtype=np.float32)
        else:
            audio = np.concatenate(chunks, axis=0).astype(np.float32, copy=False)

        return RecordingResult(
            started_at=started_at,
            sample_rate=self.sample_rate,
            channels=self.channels,
            audio=audio,
        )

    def abort(self) -> None:
        with self._lock:
            stream = self._stream
            self._stream = None
            self._chunks = []
            self._started_at = None

        if stream is not None:
            stream.abort()
            stream.close()

    def _on_audio(self, indata: np.ndarray, frames: int, time_info, status) -> None:
        del frames, time_info
        if status:
            # Keep recording even with warnings from audio backend.
            pass
        with self._lock:
            self._chunks.append(indata.copy())

