# AVAIL

> A local AI personal assistant for calendar scheduling, inbox summaries, and Google Form filling. Your personal data stays on your own machine.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Flask](https://img.shields.io/badge/Flask-web%20app-black)
![Ollama](https://img.shields.io/badge/Ollama-local%20AI-orange)
![License](https://img.shields.io/badge/license-MIT-green)

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Privacy](#privacy)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

## Overview

AVAIL is a personal assistant for everyday admin work: scheduling, reading email, and filling forms. The AI runs locally through [Ollama](https://ollama.com) using the `qwen2.5:3b` model, so your requests and personal details are processed on your own laptop.

## Features

| Module | What it does |
|---|---|
| **Calendar** | Describe an event in plain words. AVAIL finds a free slot and adds it to Google Calendar after you pick a time. You can also add or delete events directly. |
| **Inbox** | Reads your latest Gmail (read-only) and summarizes each email with an urgency tag and a suggested next step. It never sends or changes mail. |
| **Forms** | Save your basic details once, paste one or more Google Form links, and AVAIL drafts the answers. Each form opens prefilled so you can review it and submit it yourself. |
| **Payments and refunds** | Planned for a future release. |

## Tech Stack

- **Backend:** Python 3.12, Flask
- **Local AI:** Ollama with Qwen2.5 3B
- **Integrations:** Google Calendar API, Gmail API (OAuth 2.0)
- **Frontend:** HTML, CSS, and vanilla JavaScript

## Getting Started

### Prerequisites

- Windows 10 or 11 (the commands below use Command Prompt)
- [Python 3.12](https://www.python.org/downloads/)
- [Ollama](https://ollama.com)
- A Google account for testing

### 1. Download the local model

```bash
ollama pull qwen2.5:3b
```

### 2. Clone the repository and create a virtual environment

```bash
git clone https://github.com/<your-username>/AVAIL.git
cd AVAIL
python -m venv venv
venv\Scripts\activate
pip install ollama flask python-docx google-api-python-client google-auth-oauthlib google-auth-httplib2
```

### 3. Set up Google access

1. Go to [Google Cloud Console](https://console.cloud.google.com) and create a project named `AVAIL`.
2. Enable the **Google Calendar API** and the **Gmail API**.
3. Configure the OAuth consent screen as **External** and add your test account as a test user.
4. Create an **OAuth client ID** of type **Desktop app**, download the JSON file, and save it in the project folder as `credentials.json`.

### 4. Run the app

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. The first time you use Calendar or Inbox, Google will ask you to sign in and approve access.

## Usage

- **Calendar:** type a request such as `book a 30-min call with Ravi tomorrow at 11:00`, click **Add to calendar**, and choose a free slot.
- **Inbox:** click **Check Gmail** to load and summarize your five most recent inbox emails.
- **Forms:** save your details, paste a Google Form link, click **Fill forms**, then open each prefilled form and press **Submit** yourself.

## Privacy

- The language model runs locally. No prompts are sent to a cloud AI service.
- Your basic details are saved in `data/profile.json` on your machine.
- Google sign-in tokens are saved locally in `token.json` and `token_gmail.json`.
- AVAIL never submits a Google Form or sends an email on your behalf.

Calendar and Gmail requests do go to Google's servers, because that is how those services work.

## Roadmap

- [ ] Payments and refunds module
- [ ] Support for PDF forms
- [ ] Voice input

## Contributing

Contributions are welcome. Please open an issue first to discuss a change.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
