from cortex.voice.voice_input import VoiceInput

voice = VoiceInput(duration=5)

audio_file = voice.record()

print("Saved audio:", audio_file)