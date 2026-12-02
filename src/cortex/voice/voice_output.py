
import pyttsx3


class VoiceOutput:

    def __init__(self, rate=175, volume=1.0):

        self.engine = pyttsx3.init()

        self.engine.setProperty("rate", rate)
        self.engine.setProperty("volume", volume)

    def speak(self, text):

        if not isinstance(text, str) or not text.strip():
            return

        print("\nCORTEX: Speaking...")

        self.engine.say(text)
        self.engine.runAndWait()
