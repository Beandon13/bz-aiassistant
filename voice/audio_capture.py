import pyaudio
import numpy as np
from threading import Thread, Event
from typing import Callable, Optional

class AudioCapture:
    """Captures audio from microphone with amplitude callback for visualization."""

    def __init__(self, sample_rate: int = 16000, chunk_size: int = 1024):
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.audio = pyaudio.PyAudio()
        self.is_recording = False
        self.stop_event = Event()
        self.audio_data = []
        self.amplitude_callback: Optional[Callable[[float], None]] = None
        self.record_thread: Optional[Thread] = None

    def start_recording(self, amplitude_callback: Optional[Callable[[float], None]] = None):
        """Start recording audio from microphone.

        Args:
            amplitude_callback: Optional callback that receives amplitude values for visualization
        """
        if self.is_recording:
            return

        self.is_recording = True
        self.stop_event.clear()
        self.audio_data = []
        self.amplitude_callback = amplitude_callback

        def record_loop():
            try:
                stream = self.audio.open(
                    format=pyaudio.paInt16,
                    channels=1,
                    rate=self.sample_rate,
                    input=True,
                    frames_per_buffer=self.chunk_size
                )

                while not self.stop_event.is_set():
                    data = stream.read(self.chunk_size)
                    self.audio_data.append(data)

                    # Calculate amplitude for visualization
                    if self.amplitude_callback:
                        audio_array = np.frombuffer(data, dtype=np.int16)
                        amplitude = np.sqrt(np.mean(audio_array**2))
                        self.amplitude_callback(amplitude)

                stream.stop_stream()
                stream.close()
            except Exception as e:
                print(f"Audio capture error: {e}")
                self.is_recording = False

        self.record_thread = Thread(target=record_loop, daemon=True)
        self.record_thread.start()

    def stop_recording(self) -> np.ndarray:
        """Stop recording and return audio as float32 numpy array.

        Returns:
            Audio data normalized to float32 range [-1, 1]
        """
        if not self.is_recording:
            return np.array([], dtype=np.float32)

        self.stop_event.set()
        if self.record_thread:
            self.record_thread.join(timeout=2.0)
        self.is_recording = False

        # Convert to numpy array and normalize
        if self.audio_data:
            all_data = b''.join(self.audio_data)
            audio_array = np.frombuffer(all_data, dtype=np.int16)
            return audio_array.astype(np.float32) / 32768.0
        return np.array([], dtype=np.float32)

    def is_active(self) -> bool:
        """Check if currently recording."""
        return self.is_recording

    def cleanup(self):
        """Clean up audio resources."""
        if self.is_recording:
            self.stop_recording()
        self.audio.terminate()
