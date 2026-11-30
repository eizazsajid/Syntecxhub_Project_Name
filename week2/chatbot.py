"""
Simple Rule-Based Chatbot
=========================
Syntecxhub Virtual AI Internship — Week 2, Project 1 (AI domain).

What it is:
    A console chatbot that works by PATTERN MATCHING only.
    It does NOT use any AI model, API, or the internet.
    It matches what you type against a list of rules (intents) and a
    small knowledge base of AI questions, then replies with a
    prepared answer.

How it works:
    1. Your message is cleaned up (lowercase, no punctuation).
    2. The bot checks the intent rules first:
       greeting, help, small talk, name, time, date, joke,
       thanks, and goodbye.
    3. If no intent matches, it searches the knowledge base
       (knowledge_base.json) for keywords about AI topics.
    4. If nothing matches, it says so politely and suggests
       what you can ask.
    5. Every message and reply is saved to conversation_log.txt
       with the date and time, so the full chat history is kept.

How to run it:
    python3 chatbot.py

Type 'bye', 'exit' or 'quit' to stop the chat.
No extra packages are needed — only the Python standard library.
"""

import json
import os
import random
import re
from datetime import datetime

# ---- files used by the bot (same folder as this script) -------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KB_FILE = os.path.join(BASE_DIR, "knowledge_base.json")
LOG_FILE = os.path.join(BASE_DIR, "conversation_log.txt")

# ---- intent rules: (intent name, [patterns], [possible replies]) ---
# A pattern is a regular expression matched against the cleaned input.
INTENTS = [
    ("greeting",
     [r"\b(hi|hello|hey|salam|assalam|aoa|good morning|good afternoon|good evening)\b"],
     ["Hello! Nice to see you. How can I help you today?",
      "Hi there! Ask me something about AI, or type 'help' to see what I can do.",
      "Assalam-o-Alaikum! I am a simple rule-based chatbot. How can I help?"]),
    ("help",
     [r"\bhelp\b", r"what can you do", r"\boptions\b", r"\bcommands\b"],
     ["Here is what I can do:\n"
      "  - Say hello and chat a little (try: 'how are you')\n"
      "  - Answer simple AI questions (try: 'what is machine learning')\n"
      "  - Tell the time or date (try: 'what time is it')\n"
      "  - Tell a joke (try: 'tell me a joke')\n"
      "  - Type 'bye' to end the chat."]),
    ("how_are_you",
     [r"how are you", r"how are u", r"how do you feel", r"how's it going"],
     ["I am just a program, so I do not have feelings — but I am working fine! How are you?",
      "I am doing well, thank you! What would you like to ask about AI?"]),
    ("name",
     [r"your name", r"who are you", r"what are you", r"introduce yourself"],
     ["I am a simple rule-based chatbot, built by Eizaz Sajid for the "
      "Syntecxhub Virtual AI Internship (Week 2). I answer by matching "
      "patterns — I do not use any AI model."]),
    ("time",
     [r"what time", r"what is the time", r"\btime\b.*\bnow\b", r"current time"],
     []),  # handled specially below (needs the real clock)
    ("date",
     [r"what.*date", r"today.*date", r"which day is it", r"what day is it"],
     []),  # handled specially below
    ("joke",
     [r"\bjoke\b", r"make me laugh", r"say something funny"],
     ["Why do programmers prefer dark mode? Because light attracts bugs!",
      "I told my computer I needed a break, and now it will not stop sending me KitKat ads.",
      "Why did the neural network go to therapy? Too many hidden layers of problems."]),
    ("thanks",
     [r"\bthank", r"\bshukran\b", r"\bshukriya\b"],
     ["You are welcome!",
      "Anytime! Ask me something else about AI if you like."]),
    ("goodbye",
     [r"\bbye\b", r"\bgoodbye\b", r"\bexit\b", r"\bquit\b", r"see you"],
     ["Goodbye! Thanks for chatting with me.",
      "Bye! Come back anytime you want to ask about AI."]),
]

FALLBACK_REPLIES = [
    "Sorry, I did not understand that. I am a simple rule-based bot — "
    "try asking about AI (for example: 'what is machine learning'), "
    "or type 'help' to see what I can do.",
    "Hmm, I do not have an answer for that yet. Try 'help' to see the "
    "things I can talk about.",
]


def clean(text):
    """Lowercase the text and remove punctuation, for matching."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def load_knowledge_base():
    """Load the AI questions and answers from knowledge_base.json."""
    with open(KB_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["entries"]


def find_intent(cleaned_text):
    """Return (intent_name, replies) if a rule matches, else (None, None)."""
    for name, patterns, replies in INTENTS:
        for pattern in patterns:
            if re.search(pattern, cleaned_text):
                return name, replies
    return None, None


def find_in_knowledge_base(cleaned_text, entries):
    """Return the answer if any entry's keywords appear in the text."""
    for entry in entries:
        for keyword in entry["keywords"]:
            if keyword in cleaned_text:
                return entry["answer"]
    return None


def log_line(log_file, who, message):
    """Append one line to the conversation log with a timestamp."""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    safe_message = message.replace("\n", " ")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{stamp}] {who}: {safe_message}\n")


def get_reply(user_text, kb_entries):
    """Work out the bot's reply and whether the chat should end."""
    cleaned = clean(user_text)

    # Empty input
    if not cleaned:
        return "Please type something, or type 'bye' to end the chat.", False

    intent, replies = find_intent(cleaned)

    # Goodbye ends the chat
    if intent == "goodbye":
        return random.choice(replies), True

    # Time and date need the real clock, not a fixed reply
    if intent == "time":
        now = datetime.now().strftime("%I:%M %p")
        return f"The time is {now}.", False
    if intent == "date":
        today = datetime.now().strftime("%A, %d %B %Y")
        return f"Today is {today}.", False

    # Any other matched intent
    if intent is not None:
        return random.choice(replies), False

    # No intent matched — try the knowledge base
    answer = find_in_knowledge_base(cleaned, kb_entries)
    if answer is not None:
        return answer, False

    # Nothing matched
    return random.choice(FALLBACK_REPLIES), False


def main():
    kb_entries = load_knowledge_base()

    print("=" * 55)
    print("Simple Rule-Based Chatbot")
    print("Syntecxhub Virtual AI Internship — Week 2, Project 1")
    print("Built by Eizaz Sajid (pattern matching only, no AI model)")
    print("Type 'help' to see what I can do, 'bye' to end the chat.")
    print("=" * 55)

    log_line(LOG_FILE, "System",
             "Chat started. Simple Rule-Based Chatbot (Syntecxhub Week 2).")

    while True:
        try:
            user_text = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nBot: Goodbye! Thanks for chatting with me.")
            log_line(LOG_FILE, "Bot", "Goodbye! Thanks for chatting with me.")
            break

        log_line(LOG_FILE, "You", user_text)
        reply, end_chat = get_reply(user_text, kb_entries)
        print(f"Bot: {reply}")
        log_line(LOG_FILE, "Bot", reply)

        if end_chat:
            break

    log_line(LOG_FILE, "System", "Chat ended.")
    print(f"(Full conversation saved to {os.path.basename(LOG_FILE)})")


if __name__ == "__main__":
    main()
