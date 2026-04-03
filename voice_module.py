"""Voice input and output utilities."""

import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

import pyttsx3
import speech_recognition as sr


class VoiceEngine:
    """Handles microphone input and spoken replies."""

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.engine = pyttsx3.init()
        self.lock = threading.Lock()
        self.language_profiles = ["en-IN", "te-IN"]
        self._configure_voice()
        self._configure_recognizer()

    def _configure_voice(self):
        """Configure speech rate and choose a pleasant voice if available."""
        self.engine.setProperty("rate", 210)
        self.engine.setProperty("volume", 1.0)

        voices = self.engine.getProperty("voices")
        for voice in voices:
            name = getattr(voice, "name", "").lower()
            if "female" in name or "zira" in name or "heera" in name:
                self.engine.setProperty("voice", voice.id)
                break

    def _configure_recognizer(self):
        """Tune the recognizer so voice capture finishes faster."""
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.45
        self.recognizer.non_speaking_duration = 0.2
        self.recognizer.phrase_threshold = 0.2
        self.recognizer.operation_timeout = 3

    def listen(self, timeout=2, phrase_time_limit=2):
        """
        Capture audio from the microphone and convert it into text.

        The recognizer tries a fast Indian-English pass first and then
        races a Telugu fallback in parallel if needed.
        """
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.2)
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit,
                )
        except sr.WaitTimeoutError as error:
            raise RuntimeError(
                "I did not hear anything. Please click the mic and speak immediately."
            ) from error
        except AttributeError as error:
            raise RuntimeError(
                "Microphone support is missing. Please install PyAudio or use the text box."
            ) from error
        except OSError as error:
            raise RuntimeError(
                "I could not access the microphone. Check your mic permissions and device connection."
            ) from error

        try:
            text = self.recognizer.recognize_google(audio, language="en-IN")
            return text.strip()
        except sr.UnknownValueError:
            pass
        except sr.RequestError as error:
            raise RuntimeError(
                "Speech service is unavailable. Please check your internet connection."
            ) from error

        with ThreadPoolExecutor(max_workers=len(self.language_profiles)) as executor:
            futures = [
                executor.submit(self._recognize_with_language, audio, language)
                for language in self.language_profiles
            ]
            request_error = None

            for future in as_completed(futures):
                try:
                    text = future.result()
                except sr.UnknownValueError:
                    continue
                except sr.RequestError as error:
                    request_error = error
                    continue

                if text:
                    return text.strip()

        if request_error:
            raise RuntimeError(
                "Speech service is unavailable. Please check your internet connection."
            ) from request_error

        raise RuntimeError("I could not understand the voice command clearly.")

    def _recognize_with_language(self, audio, language):
        return self.recognizer.recognize_google(audio, language=language)

    def speak(self, text):
        """Speak a response aloud using text-to-speech."""
        with self.lock:
            self.engine.say(text)
            self.engine.runAndWait()
