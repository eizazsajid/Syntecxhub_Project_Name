# Simple Rule-Based Chatbot

**Syntecxhub Virtual AI Internship — Week 2, Project 1 (AI domain)**
**Built by Eizaz Sajid**

A console chatbot that works by **pattern matching only**. It does not use any
AI model, API key, or the internet — just Python's standard library.

## What it does

- **Greeting / small talk** — says hello, answers "how are you", "what is
  your name", "thank you", and says goodbye.
- **Help** — type `help` and it lists everything it can do.
- **Time and date** — answers with the real clock ("what time is it").
- **Jokes** — tells a short programming joke.
- **AI knowledge base** — answers simple questions about AI topics:
  Artificial Intelligence, Machine Learning, Deep Learning, Neural Networks,
  NLP, Computer Vision, Python in AI, chatbots, AI vs ML vs Deep Learning,
  and Fasal Doctor. The questions and answers live in `knowledge_base.json`,
  so new ones can be added without touching the code.
- **Fallback** — if it does not understand, it says so honestly and suggests
  what to ask.
- **Conversation logging** — every message and reply is saved with a
  timestamp in `conversation_log.txt`.

## Files

| File | What it is |
|---|---|
| `chatbot.py` | The chatbot program (run this). |
| `knowledge_base.json` | The small AI question-and-answer knowledge base (10 topics). |
| `conversation_log.txt` | Created when you run the bot — the full saved chat history. |
| `README.md` | This file. |

## How to run it

You need Python 3 (no extra packages to install).

```bash
python3 chatbot.py
```

Then type your messages. Type `bye`, `exit`, or `quit` to end the chat.

## Sample conversation (real test run, 30 November 2026)

```
=======================================================
Simple Rule-Based Chatbot
Syntecxhub Virtual AI Internship — Week 2, Project 1
Built by Eizaz Sajid (pattern matching only, no AI model)
Type 'help' to see what I can do, 'bye' to end the chat.
=======================================================
You: hello
Bot: Hi there! Ask me something about AI, or type 'help' to see what I can do.
You: what can you do
Bot: Here is what I can do:
  - Say hello and chat a little (try: 'how are you')
  - Answer simple AI questions (try: 'what is machine learning')
  - Tell the time or date (try: 'what time is it')
  - Tell a joke (try: 'tell me a joke')
  - Type 'bye' to end the chat.
You: what is your name
Bot: I am a simple rule-based chatbot, built by Eizaz Sajid for the
Syntecxhub Virtual AI Internship (Week 2). I answer by matching patterns —
I do not use any AI model.
You: how are you
Bot: I am just a program, so I do not have feelings — but I am working fine!
How are you?
You: what is machine learning
Bot: Machine Learning is a part of AI where the computer learns from examples
(data) instead of following fixed rules written by a programmer. The more good
data it sees, the better its predictions get.
You: what is deep learning
Bot: Deep Learning is a part of Machine Learning that uses multi-layer neural
networks. It is very good at images, speech, and language tasks, but it needs
a lot of data and computing power.
You: tell me a joke
Bot: I told my computer I needed a break, and now it will not stop sending me
KitKat ads.
You: what time is it
Bot: The time is 06:23 AM.
You: what is the date today
Bot: Today is Monday, 30 November 2026.
You: what is the capital of France
Bot: Hmm, I do not have an answer for that yet. Try 'help' to see the things
I can talk about.
You: thank you
Bot: Anytime! Ask me something else about AI if you like.
You: bye
Bot: Goodbye! Thanks for chatting with me.
(Full conversation saved to conversation_log.txt)
```

(The time/date shown come from the computer's own clock, so they will show
your local time on your laptop.)

## How it was tested

- 12-message test run covering every intent: greeting, help, name, small
  talk, two knowledge-base questions, joke, time, date, an unknown question
  (fallback), thanks, and goodbye — all replies correct.
- Edge cases tested: "salam" greeting, "what is fasal doctor" (knowledge
  base), empty input (polite prompt, no crash), "exit" to end the chat.
- `conversation_log.txt` verified: all messages and replies saved with
  timestamps, and new chats append to the same file.

## Note on the assignment PDF

The Week 2 assignment PDF link (Google Drive) only showed a preview image,
so its text could not be read directly. This project was built to the
assignment spec given with the task: a pattern-matching console chatbot with
greeting / help / small-talk intents, a small knowledge base for domain
questions, console interaction, and conversation-history logging. Only
Project 1 was built — Project 2 (Sentiment Analysis) was not attempted,
because only one of the two Week 2 projects is required.

## Next step (not done here)

Upload these files to the public GitHub repo
`github.com/eizazsajid/Syntecxhub_Project_Name` and submit the official
Syntecxhub submission form when its link is available.
