import speech_recognition as sr
from typing import Optional

class VoiceHandler:
    """Handles voice input and speech-to-text conversion"""

    def __init__(self):
        self.recognizer = sr.Recognizer()
        # Adjust for ambient noise
        self.recognizer.energy_threshold = 4000
        self.recognizer.dynamic_energy_threshold = True

    def record_and_transcribe(
        self,
        timeout: int = 5,
        phrase_time_limit: int = 10
    ) -> str:
        """Record audio from microphone and transcribe to text"""

        try:
            with sr.Microphone() as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

                # Listen for audio
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )

                # Transcribe using Google Speech Recognition
                text = self.recognizer.recognize_google(audio)
                return text

        except sr.WaitTimeoutError:
            raise Exception("No speech detected. Please try again.")
        except sr.UnknownValueError:
            raise Exception("Could not understand audio. Please speak clearly.")
        except sr.RequestError as e:
            raise Exception(f"Speech recognition service error: {str(e)}")
        except Exception as e:
            raise Exception(f"Error recording audio: {str(e)}")

    def transcribe_audio_file(self, audio_file_path: str) -> str:
        """Transcribe audio from a file"""

        try:
            with sr.AudioFile(audio_file_path) as source:
                audio = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio)
                return text

        except Exception as e:
            raise Exception(f"Error transcribing audio file: {str(e)}")
