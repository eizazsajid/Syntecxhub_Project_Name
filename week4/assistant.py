"""
assistant.py — Personal Voice Assistant (Syntecxhub Week 4, Project 1).

A voice assistant that:
  * listens to spoken commands (SpeechRecognition) or typed commands,
  * maps each command to an action with simple rules (commands.py),
  * answers out loud with text-to-speech (pyttsx3 / gTTS) when available.

Run:
    python assistant.py            # voice if a mic is available, else text
    python assistant.py --text     # force typed commands (no microphone)

Sample commands:
    hello
    what is the time
    what is the date
    search for Python tutorials
    open youtube
    open calculator
    tell me a joke
    who are you
    help
    exit
"""

import argparse
import sys

from commands import handle_command
from speech import Listener, Speaker


def main():
    parser = argparse.ArgumentParser(description="Personal Voice Assistant")
    parser.add_argument("--text", action="store_true",
                        help="force typed commands instead of voice input")
    args = parser.parse_args()

    speaker = Speaker()
    listener = Listener(force_text=args.text)

    print("=" * 60)
    print("  PERSONAL VOICE ASSISTANT — Syntecxhub Week 4 (Project 1)")
    print("=" * 60)
    mode = "voice" if listener.use_voice else "text (type your commands)"
    print(f"Input mode : {mode}")
    print(f"Voice out  : {speaker.mode}")
    print("Type 'help' for sample commands, 'exit' to stop.\n")

    speaker.speak("Hello! I am your personal voice assistant. How can I help you?")

    while True:
        try:
            command = listener.listen()
        except KeyboardInterrupt:
            speaker.speak("Goodbye! Have a great day.")
            break

        response, should_exit = handle_command(command)
        speaker.speak(response)
        if should_exit:
            break

    return 0


if __name__ == "__main__":
    sys.exit(main())
