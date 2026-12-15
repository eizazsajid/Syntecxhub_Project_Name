"""
commands.py — Rule mapping: user command text -> action.

Each handler returns (response_text, should_exit). Actions that open a
browser/app use the standard library only (webbrowser / os / subprocess)
and fail gracefully with a helpful message instead of crashing.
"""

import datetime
import os
import random
import subprocess
import sys
import urllib.parse
import webbrowser

# Websites the assistant can open by name: "open youtube", "open github"...
WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "linkedin": "https://www.linkedin.com",
    "gmail": "https://mail.google.com",
    "wikipedia": "https://www.wikipedia.org",
    "facebook": "https://www.facebook.com",
    "instagram": "https://www.instagram.com",
}

# Desktop apps per platform: "open calculator", "open notepad"...
APPS = {
    "calculator": {"win32": "calc", "darwin": "Calculator", "linux": "gnome-calculator"},
    "notepad": {"win32": "notepad", "darwin": "TextEdit", "linux": "gedit"},
    "browser": {"win32": "start chrome", "darwin": "Safari", "linux": "xdg-open https://www.google.com"},
}

JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the computer catch a cold? It left its Windows open!",
    "What do you call a fish without eyes? A fsh!",
    "Why was the math book sad? It had too many problems.",
    "How does a computer get drunk? It takes screenshots!",
]

HELP_TEXT = (
    "Here are some things you can ask me: "
    "'what is the time', 'what is the date', 'search for Python tutorials', "
    "'open youtube', 'open calculator', 'tell me a joke', "
    "'who are you', or 'exit' to stop."
)


def _open_url(url):
    """Open a URL in the default browser; return True on success."""
    try:
        return webbrowser.open(url)
    except Exception:
        return False


def _open_app(name):
    """Launch a desktop app by friendly name; return True on success."""
    platform = sys.platform if sys.platform in ("win32", "darwin") else "linux"
    command = APPS.get(name, {}).get(platform)
    if not command:
        return False
    try:
        if platform == "darwin":
            subprocess.Popen(["open", "-a", command])
        elif platform == "win32":
            os.system(f"start {command}")
        else:
            subprocess.Popen(command.split(), stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        return True
    except Exception:
        return False


def handle_command(raw_text):
    """
    Map a command string to an action via simple rule matching.
    Returns (response, should_exit). Unknown commands get a helpful
    fallback message — never an exception.
    """
    if raw_text is None or not raw_text.strip():
        return "I did not catch that. Please say or type a command.", False

    text = raw_text.strip().lower().rstrip(".!?")

    # --- Exit -------------------------------------------------------------
    if text in ("exit", "quit", "stop", "bye", "goodbye", "close"):
        return "Goodbye! Have a great day.", True

    # --- Greetings --------------------------------------------------------
    if any(word in text for word in ("hello", "hi", "hey", "salam", "assalam")):
        return "Hello! How can I help you today?", False

    # --- Identity ---------------------------------------------------------
    if "who are you" in text or "your name" in text:
        return ("I am your Personal Voice Assistant, built by Eizaz Sajid "
                "for the Syntecxhub AI internship."), False

    # --- Time -------------------------------------------------------------
    if "time" in text:
        now = datetime.datetime.now().strftime("%I:%M %p")
        return f"The current time is {now}.", False

    # --- Date / day -------------------------------------------------------
    if "date" in text or "today" in text or "day" in text:
        today = datetime.date.today().strftime("%A, %d %B %Y")
        return f"Today is {today}.", False

    # --- Joke -------------------------------------------------------------
    if "joke" in text:
        return random.choice(JOKES), False

    # --- Help -------------------------------------------------------------
    if "help" in text or "what can you do" in text:
        return HELP_TEXT, False

    # --- Web search -------------------------------------------------------
    if text.startswith("search"):
        query = text.replace("search for", "", 1).replace("search", "", 1).strip()
        if not query:
            return "What should I search for? Try: 'search for Python tutorials'.", False
        url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)
        if _open_url(url):
            return f"Searching the web for '{query}'.", False
        return f"I could not open the browser, but here is the search link: {url}", False

    # --- Open website / app ----------------------------------------------
    if text.startswith("open"):
        target = text.replace("open", "", 1).strip()
        if not target:
            return "What should I open? Try: 'open youtube' or 'open calculator'.", False
        if target in WEBSITES:
            if _open_url(WEBSITES[target]):
                return f"Opening {target}.", False
            return f"I could not open the browser. Here is the link: {WEBSITES[target]}", False
        if target in APPS:
            if _open_app(target):
                return f"Opening {target}.", False
            return f"Sorry, I could not start {target} on this computer.", False
        # Unknown target: treat it as a web search so the user still gets help.
        url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(target)
        if _open_url(url):
            return (f"I don't know '{target}' yet, so I searched the web for it. "
                    f"Known sites: {', '.join(sorted(WEBSITES))}. "
                    f"Known apps: {', '.join(sorted(APPS))}."), False
        return f"Sorry, I don't know how to open '{target}' yet.", False

    # --- Unknown command --------------------------------------------------
    return (f"Sorry, I don't understand '{raw_text.strip()}'. "
            "Type 'help' to see what I can do."), False
