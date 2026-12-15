# Week 4 — Personal Voice Assistant

Syntecxhub Virtual AI Internship · Domain: Artificial Intelligence · Project 1
Author: Eizaz Sajid

A personal voice assistant in Python. It listens to spoken commands
(speech-to-text), maps each command to an action with simple rules, and
answers out loud (text-to-speech). If no microphone or audio library is
available, it automatically falls back to typed commands and printed
answers — so it runs on any machine.

## Features

- **Speech-to-text** with the `SpeechRecognition` library (Google Web
  Speech API), with automatic fallback to typed input.
- **Rule-based command mapping** (`commands.py`):
  - tell the current **time** and **date**
  - **search the web** ("search for Python tutorials")
  - **open websites** (YouTube, Google, GitHub, LinkedIn, Gmail, Wikipedia…)
  - **open desktop apps** (calculator, notepad, browser)
  - tell a **joke**, greet, introduce itself, show **help**
- **Text-to-speech** with `pyttsx3` (offline), `gTTS` fallback, and a
  print fallback so it never crashes without audio.
- **Robust error handling**: unknown commands, empty input, missing
  microphone, speech-service errors and missing TTS engines are all
  handled with helpful messages.

## Project structure

```
personal-voice-assistant/
├── assistant.py      # main program (run this)
├── commands.py       # rule mapping: command text -> action
├── speech.py         # speech-to-text + text-to-speech with fallbacks
├── requirements.txt
├── output/           # test transcript + screenshot
└── README.md
```

## Setup

```bash
pip install -r requirements.txt
```

> Note: `PyAudio` (microphone access) can need system packages
> (e.g. `portaudio` on Linux). The assistant works without it in
> text mode.

## How to run

```bash
python assistant.py          # voice input if a mic is available
python assistant.py --text   # typed commands (no microphone needed)
```

## Sample commands

| Say / type | What happens |
|---|---|
| `hello` | Greeting |
| `what is the time` | Tells the current time |
| `what is the date` | Tells today's date and day |
| `search for Python tutorials` | Opens a Google search |
| `open youtube` | Opens YouTube in the browser |
| `open calculator` | Launches the calculator app |
| `tell me a joke` | Tells a random joke |
| `who are you` | Introduces the assistant |
| `help` | Lists sample commands |
| `exit` | Stops the assistant |

## Screenshots

Test session (text mode) — full transcript in `output/test_transcript.txt`:

![Voice assistant test session](output/assistant_screenshot.png)

## What I learned

- How speech-to-text and text-to-speech pipelines fit together.
- Designing rule-based command mapping that is easy to extend.
- Defensive programming: optional libraries, microphone/audio failures
  and unknown commands must never crash the program.
