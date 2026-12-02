
from cortex.voice.voice_conversation import VoiceConversation


class FakeVoiceInput:

    def __init__(self):
        self.messages = [
            "Hello Cortex",
            "How are you?",
            "exit"
        ]

    def record(self):
        print("\n[TEST] Recording simulated...")
        return self.messages.pop(0)


class FakeSpeechToText:

    def transcribe(self, audio_file):
        return audio_file


class FakeVoiceOutput:

    def speak(self, text):
        print(f"[TEST VOICE OUTPUT]: {text}")


def process_message(message):

    if message == "Hello Cortex":
        return "Hello! How can I help you?"

    if message == "How are you?":
        return "I am working properly. What would you like to do?"

    return "I received your message."


conversation = VoiceConversation()

# Replace real hardware components with test components.
conversation.voice_input = FakeVoiceInput()
conversation.speech_to_text = FakeSpeechToText()
conversation.voice_output = FakeVoiceOutput()

conversation.start(process_message)
