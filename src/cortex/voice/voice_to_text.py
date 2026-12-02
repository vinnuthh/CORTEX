
from pathlib import Path

from cortex.brain.llm import client


class SpeechToText:

    def __init__(self, model="whisper-large-v3-turbo"):
        self.model = model

    def transcribe(self, audio_file):

        audio_path = Path(audio_file)

        if not audio_path.exists():
            raise FileNotFoundError(
                f"Audio file not found: {audio_path}"
            )

        print("\nCORTEX: Converting speech to text...")

        with audio_path.open("rb") as file:
            transcription = client.audio.transcriptions.create(
                file=file,
                model=self.model,
                response_format="json",
                temperature=0.0
            )

        text = transcription.text.strip()

        if not text:
            print("CORTEX: No speech detected.")
            return ""

        print("CORTEX heard:", text)

        return text
