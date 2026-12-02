
import time
from pathlib import Path

import numpy as np
import sounddevice as sd
import soundfile as sf


class VoiceInput:

    def __init__(
        self,
        sample_rate=16000,
        device=1,
        silence_duration=1.5,
        max_duration=120,
        start_timeout=15,
        silence_threshold=0.015
    ):

        self.sample_rate = sample_rate
        self.device = device
        self.silence_duration = silence_duration
        self.max_duration = max_duration
        self.start_timeout = start_timeout
        self.silence_threshold = silence_threshold

        self.output_dir = Path("data/audio")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.audio_file = self.output_dir / "recording.wav"

    def record(self):

        print("\nCORTEX: Waiting for you to speak...")
        print("CORTEX: Start speaking whenever you're ready.")

        block_size = 1024
        audio_chunks = []

        speech_started = False
        silence_started = None

        start_time = time.monotonic()

        with sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
            device=self.device,
            blocksize=block_size
        ) as stream:

            while True:

                audio_block, overflowed = stream.read(block_size)

                current_time = time.monotonic()

                elapsed = current_time - start_time

                if elapsed >= self.max_duration:
                    print("\nCORTEX: Maximum recording duration reached.")
                    break

                rms = float(
                    np.sqrt(np.mean(audio_block ** 2))
                )

                is_speech = rms >= self.silence_threshold

                if not speech_started:

                    if is_speech:
                        speech_started = True
                        print("\nCORTEX: Listening...")
                        audio_chunks.append(audio_block.copy())

                    elif elapsed >= self.start_timeout:
                        raise TimeoutError(
                            "No speech detected. Please try again."
                        )

                    continue

                audio_chunks.append(audio_block.copy())

                if is_speech:
                    silence_started = None

                else:

                    if silence_started is None:
                        silence_started = current_time

                    elif (
                        current_time - silence_started
                        >= self.silence_duration
                    ):
                        print("\nCORTEX: Speech finished.")
                        break

        if not audio_chunks:
            raise RuntimeError("No audio was recorded.")

        audio_data = np.concatenate(audio_chunks, axis=0)

        sf.write(
            self.audio_file,
            audio_data,
            self.sample_rate
        )

        print("CORTEX: Recording saved.")

        return self.audio_file
