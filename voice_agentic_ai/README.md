# JARVIS — Voice Agentic AI Assistant

A modular, voice-controlled AI assistant featuring a futuristic HUD interface, extensive RegEx-based text processing, agentic workflow routing, and CSV-based conversation persistence. Built with Python, PyQt6, and Groq's LLaMA 3.3 70B.

## Architecture

```
User Voice/Text Input
        │
        ▼
┌───────────────────────┐
│   Voice Module        │ ◄── SpeechRecognition (Google API)
│   (pyttsx3 / PyAudio) │ ◄── pyttsx3 SAPI5 (Windows TTS)
└───────┬───────────────┘
        │
        ▼
┌───────────────────────┐
│   RegEx Processor     │ ◄── 15+ patterns: greetings, dates,
│   (Pattern Matching)  │     emails, phones, intents, commands
└───────┬───────────────┘
        │
        ▼
┌───────────────────────┐
│   Agentic Router      │ ◄── Direct routing for simple patterns
│   (Intent-based)      │     (greetings, thanks, farewells)
└───────┬───────────────┘
        │ Complex queries
        ▼
┌───────────────────────┐
│   Groq LLM Engine     │ ◄── LLaMA 3.3 70B with Tool Calling
│   (Function Calling)  │     25 tools across 10 skills
└───────┬───────────────┘
        │
        ▼
┌───────────────────────┐
│   CSV Logger          │ ◄── conversations.csv, tasks.csv, notes.csv
│   (Pandas + csv)      │
└───────────────────────┘
```

## Features

### Voice I/O
- **Speech-to-Text**: Google Speech Recognition via `SpeechRecognition`
- **Text-to-Speech**: Windows SAPI5 via `pyttsx3` with deep male voice

### RegEx & Pattern Matching (Extensive)
- Greeting / Farewell / Thank-you detection
- Date extraction (absolute: `16/05/2026`, relative: `tomorrow`, named: `May 16, 2026`)
- Email ID extraction & validation (`user@domain.com`)
- Phone number extraction & validation (Indian/international formats)
- Command keyword detection (30+ commands)
- Intent classification (12 categories via OrderedDict priority rules)
- Keyword frequency analysis via `collections.Counter`

### GenAI / LLM Integration
- Groq API with **LLaMA 3.3 70B Versatile**
- Function/tool calling with 25 registered tools
- Error recovery for malformed tool calls

### Agentic Workflow
- Multi-stage pipeline: RegEx → Route → LLM → Log
- Direct response for greetings/thanks (no LLM call, saves latency)
- Intent-based routing to appropriate skills
- Context enrichment: extracted entities passed to LLM

### Task & Note Management
- Add tasks with priority levels (high/medium/low)
- Show tasks with filtering (pending/completed/today/high_priority)
- Complete and delete tasks
- Save, show, and search notes
- All data persisted in CSV files

### CSV Data Persistence
- `conversations.csv`: All user-AI exchanges with timestamp, intent, entities
- `tasks.csv`: Task management with ID, description, status, priority, dates
- `notes.csv`: Notes with ID, title, content, timestamp

### 10 Loaded Skills
| Skill | Tools | Description |
|---|---|---|
| datetime_skill | 3 | Current date, time, datetime |
| email_skill | 3 | Send, read, check email |
| file_skill | 1 | Create, read, write, append files |
| memory_skill | 4 | Remember, recall, list, forget facts |
| screenshot_skill | 1 | Take and analyze screenshots |
| system_skill | 2 | Volume control, app launching |
| task_skill | 7 | Task & note management |
| text_skill | 2 | Read & summarize text files |
| weather_skill | 2 | Weather info & forecasts |
| web_skill | 1 | Google search |

## Setup & Installation (Windows)

### Prerequisites
- Python 3.10+
- A [Groq API Key](https://console.groq.com/) (free tier available)

### Installation

```bash
# 1. Clone/navigate to project
cd Project_JARVIS

# 2. Create virtual environment
python -m venv venv

# 3. Activate and install dependencies
venv\Scripts\activate
pip install -r requirements.txt

# 4. Configure API keys
# Edit .env file and set your GROQ_API_KEY
```

### Usage

**Text Mode (for demo/debugging)**
```bash
python main.py --text
```

**Voice + GUI Mode**
```bash
python main.py
```

### Demo Commands
| Command | What It Does |
|---|---|
| `hello jarvis` | Greeting (RegEx routed, no LLM) |
| `what time is it` | Get current time (LLM + datetime tool) |
| `add task buy groceries` | Add task to CSV |
| `show my tasks` | List pending tasks with priority sorting |
| `save note meeting at 3pm with john@email.com` | Save note + extract entities |
| `remember my name is Basha` | Store fact in memory |
| `search python tutorials` | Google search |
| `thank you` | Thank-you response (RegEx routed) |
| `quit` | Graceful shutdown |

## Project Structure

```
Project_JARVIS/
├── main.py                  # Entry point
├── core/
│   ├── engine.py            # Agentic AI engine (RegEx + LLM + Routing)
│   ├── voice.py             # Speech-to-Text & Text-to-Speech
│   ├── registry.py          # Dynamic skill loading
│   ├── skill.py             # Base skill class
│   ├── regex_processor.py   # RegEx patterns & intent classification
│   └── conversation_logger.py # CSV conversation logging
├── skills/
│   ├── task_ops.py          # Task & note management
│   ├── datetime_ops.py      # Date/time operations
│   ├── file_ops.py          # File operations
│   ├── memory_ops.py        # Persistent memory
│   ├── system_ops.py        # Volume, app control
│   ├── text_ops.py          # File reading/summarization
│   ├── web_ops.py           # Google search
│   ├── email_ops.py         # Email operations
│   ├── weather_ops.py       # Weather information
│   └── screenshot_ops.py    # Screenshot capture
├── gui/
│   └── app.py               # PyQt6 HUD interface
├── conversations.csv        # Conversation logs
├── tasks.csv                # Task data
├── notes.csv                # Notes data
├── requirements.txt         # Python dependencies
└── .env                     # API keys (not committed)
```

## Technology Stack

| Area | Technology |
|---|---|
| Language | Python 3.14 |
| Voice-to-Text | SpeechRecognition + Google API |
| Text-to-Voice | pyttsx3 (SAPI5 on Windows) |
| GenAI | Groq API + LLaMA 3.3 70B |
| RegEx | Python `re`, `collections.Counter`, `OrderedDict` |
| Data Storage | CSV + Pandas |
| GUI | PyQt6 |
| Utilities | Pandas, json, csv, datetime |
