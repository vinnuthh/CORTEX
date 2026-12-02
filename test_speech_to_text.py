
from cortex.voice.voice_to_text import SpeechToText

speech = SpeechToText()

audio_file = "data/audio/recording.wav"

result = speech.transcribe(audio_file)

print("\nFinal transcription:", result)
