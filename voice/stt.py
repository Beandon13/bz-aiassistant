from faster_whisper import WhisperModel
import numpy as np
from typing import Optional

class SpeechToText:
    """Speech-to-text using faster-whisper."""

    def __init__(self, model_size: str = "base", device: str = "cpu", compute_type: str = "int8"):
        """Initialize Whisper model.

        Args:
            model_size: Model size (tiny, base, small, medium, large)
            device: Device to use (cpu or cuda)
            compute_type: Compute type (int8, float16, float32)
        """
        self.model_size = model_size
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)

    def transcribe(
        self,
        audio_array: np.ndarray,
        language: Optional[str] = None,
        vad_filter: bool = True
    ) -> str:
        """Transcribe audio array to text.

        Args:
            audio_array: Audio data as float32 numpy array (16kHz sample rate)
            language: Language code (e.g., 'en'). None for auto-detect.
            vad_filter: Enable voice activity detection filter

        Returns:
            Transcribed text
        """
        if len(audio_array) == 0:
            return ""

        segments, info = self.model.transcribe(
            audio_array,
            beam_size=5,
            vad_filter=vad_filter,
            language=language
        )

        text_parts = []
        for segment in segments:
            text_parts.append(segment.text.strip())

        return " ".join(text_parts).strip()

    def transcribe_with_timestamps(
        self,
        audio_array: np.ndarray,
        language: Optional[str] = None
    ) -> list[dict]:
        """Transcribe and return segments with timestamps.

        Returns:
            List of dicts with 'text', 'start', 'end' keys
        """
        if len(audio_array) == 0:
            return []

        segments, info = self.model.transcribe(
            audio_array,
            beam_size=5,
            vad_filter=True,
            language=language,
            word_timestamps=True
        )

        results = []
        for segment in segments:
            results.append({
                "text": segment.text.strip(),
                "start": segment.start,
                "end": segment.end
            })

        return results
