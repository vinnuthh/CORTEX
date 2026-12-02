
import re

from cortex.voice.voice_input import VoiceInput
from cortex.voice.voice_to_text import SpeechToText
from cortex.voice.voice_output import VoiceOutput


class VoiceConversation:

    EXIT_COMMANDS = {
        "exit",
        "quit",
        "stop listening",
        "goodbye cortex",
        "stop voice mode",
    }

    def __init__(self):

        self.voice_input = VoiceInput()
        self.speech_to_text = SpeechToText()
        self.voice_output = VoiceOutput()

        self.running = False

    def _is_exit_command(self, message):

        normalized = re.sub(
            r"[^a-z0-9\s]",
            " ",
            message.lower()
        )

        normalized = " ".join(normalized.split())

        if normalized in self.EXIT_COMMANDS:
            return True

        if normalized.endswith(
            (" we can exit", " you can exit", " can exit", " exit now")
        ):
            return True

        # Handle repeated natural exit phrases.
        tokens = normalized.split()

        if (
            tokens
            and tokens[-1] == "exit"
            and any(
                phrase in normalized
                for phrase in (
                    "you can exit",
                    "we can exit",
                    "now we can exit",
                )
            )
        ):
            return True

        return False

    def start(self, process_message):

        if not callable(process_message):
            raise ValueError(
                "process_message must be a callable function."
            )

        self.running = True

        print("\n================================")
        print("     CORTEX VOICE MODE")
        print("================================")

        print("\nCORTEX: Voice conversation started.")
        print("CORTEX: Say 'exit' to leave voice mode.")

        self.voice_output.speak(
            "Hello! I am Cortex. You can start speaking."
        )

        while self.running:

            try:
                audio_file = self.voice_input.record()

                user_message = self.speech_to_text.transcribe(
                    audio_file
                )

                if not user_message:
                    continue

                if self._is_exit_command(user_message):
                    self.voice_output.speak(
                        "Goodbye! Voice conversation ended."
                    )
                    self.running = False
                    break

                print(f"\nYou: {user_message}")

                response = process_message(user_message)

                if not isinstance(response, str):
                    response = str(response)

                if not response.strip():
                    response = "I could not generate a response."

                print(f"\nCORTEX: {response}")

                self.voice_output.speak(response)

            except KeyboardInterrupt:
                print("\n\nCORTEX: Voice mode stopped.")
                self.running = False

            except Exception as error:
                print(f"\nCORTEX Voice Error: {error}")

                self.voice_output.speak(
                    "Sorry, something went wrong. "
                    "You can try speaking again."
                )

        print("\nCORTEX: Voice mode ended.")

    def stop(self):
        self.running = False
