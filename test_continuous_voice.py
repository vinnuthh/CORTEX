
from cortex.voice.voice_input import VoiceInput
from cortex.voice.voice_to_text import SpeechToText

voice = VoiceInput(
    silence_duration=1.5,
    max_duration=120
)

speech = SpeechToText()

try:

    audio_file = voice.record()

    print("\nAudio saved:", audio_file)

    transcription = speech.transcribe(audio_file)

    print("\nYou said:", transcription)

except TimeoutError as error:
    print("\nCORTEX:", error)

except Exception as error:
    print("\nCORTEX Error:", error)
