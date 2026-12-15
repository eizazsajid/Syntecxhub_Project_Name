"""
speech.py — Speech input/output for the Personal Voice Assistant.

Speech-to-text: SpeechRecognition library (Google Web Speech API) when a
microphone is available. If the library or the microphone is missing, the
assistant automatically falls back to typed (text) input, so the program
runs on any machine.

Text-to-speech: pyttsx3 (offline) first, then gTTS (online) if available.
If neither works, responses are simply printed — the assistant never
crashes because of audio problems.
"""

# Optional imports — the assistant must still run without these libraries.
try:
    import speech_recognition as sr
except ImportError:  # pragma: no cover
    sr = None

try:
    import pyttsx3
except ImportError:  # pragma: no cover
    pyttsx3 = None

try:
    from gtts import gTTS
except ImportError:  # pragma: no cover
    gTTS = None


class Speaker:
    """Text-to-speech with graceful fallbacks (pyttsx3 -> gTTS -> print)."""

    def __init__(self):
        self.engine = None
        self.mode = "print"
        if pyttsx3 is not None:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty("rate", 170)
                self.mode = "pyttsx3"
            except Exception:
                # No audio driver / espeak missing etc. — fall through.
                self.engine = None
        if self.mode == "print" and gTTS is not None:
            self.mode = "gtts"

    def speak(self, text):
        """Print the response and speak it aloud if a TTS engine works."""
        print(f"Assistant: {text}")
        if self.mode == "pyttsx3" and self.engine is not None:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
                return
            except Exception:
                self.mode = "gtts" if gTTS is not None else "print"
        if self.mode == "gtts":
            try:
                import os
                import tempfile

                path = os.path.join(tempfile.gettempdir(), "assistant_reply.mp3")
                gTTS(text=text, lang="en").save(path)
                # Best-effort playback; silent if no player is installed.
                os.system(f"(mpg123 -q {path} || ffplay -nodisp -autoexit -loglevel quiet {path}) >/dev/null 2>&1")
            except Exception:
                self.mode = "print"


class Listener:
    """Speech-to-text via microphone, with typed-input fallback."""

    def __init__(self, force_text=False):
        self.recognizer = sr.Recognizer() if sr is not None else None
        self.use_voice = False
        if force_text:
            return
        if self.recognizer is not None:
            try:
                # Probe for a working microphone.
                with sr.Microphone():
                    pass
                self.use_voice = True
            except Exception:
                # No mic / no PyAudio — text mode it is.
                self.use_voice = False

    def listen(self):
        """
        Return the user's command as text, or None on empty input.
        Never raises: every failure path falls back to typed input.
        """
        if self.use_voice:
            try:
                with sr.Microphone() as source:
                    print("\nListening... (speak now)")
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=8)
                text = self.recognizer.recognize_google(audio)
                print(f"You said: {text}")
                return text.strip() or None
            except sr.WaitTimeoutError:
                print("Assistant: I did not hear anything. Please try again.")
                return None
            except sr.UnknownValueError:
                print("Assistant: Sorry, I could not understand that. Please repeat.")
                return None
            except sr.RequestError:
                print("Assistant: Speech service is unavailable (check internet). "
                      "Switching to typed commands.")
                self.use_voice = False
            except Exception:
                print("Assistant: Microphone problem. Switching to typed commands.")
                self.use_voice = False

        # Text fallback
        try:
            text = input("\nYou (type a command): ").strip()
        except (EOFError, KeyboardInterrupt):
            return "exit"
        return text or None
