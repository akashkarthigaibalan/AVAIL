AVAIL

AVAIL is a personal assistant for everyday admin work: scheduling, reading email, and filling forms. The AI runs locally through Ollama using the Qwen2.5 3B model, so your requests and personal details are processed on your own laptop.

Features
Calendar: describe an event in plain words, and AVAIL finds a free slot and adds it to Google Calendar after you pick a time. You can also add or delete events directly.
Inbox: reads your latest Gmail (read-only) and summarizes each email with an urgency tag and a suggested next step. It never sends or changes mail.
Forms: save your basic details once, paste one or more Google Form links, and AVAIL drafts the answers. Each form opens prefilled so you can review it and press Submit yourself.
Payments and refunds: planned for a future release.
Tech stack
Python, Flask
Ollama with Qwen2.5 3B (local inference)
Google Calendar API and Gmail API (OAuth 2.0)
Plain HTML, CSS, and JavaScript for the interface
Setup
Install Python 3.12 and Ollama, then run ollama pull qwen2.5:3b.
Create a virtual environment and install dependencies:
