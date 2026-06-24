# ⚽ MatchMind 2026 — AI World Cup Fan Intelligence Hub

> **Powered by IBM Granite via watsonx.ai** — Your personal AI soccer expert for FIFA World Cup 2026

[![IBM Granite](https://img.shields.io/badge/IBM-Granite%203.3%208B-0062ff?logo=ibm&logoColor=white)](https://ibm.com/watsonx)
[![Python](https://img.shields.io/badge/Python-3.10+-3776ab?logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com)

---

## 🌍 The Problem We're Solving

FIFA World Cup 2026 is the **biggest World Cup in history** — 48 teams, 12 groups, 104 matches, spanning three host nations (USA, Canada, Mexico). With so much happening across so many teams and venues, fans face real challenges:

- **Information overload** — too many teams, too many matches, no single source of quality analysis
- **Language barriers** — millions of non-English-speaking fans attending in North America
- **Shallow content** — existing fan apps offer stats without intelligence or context
- **No personalized experience** — there's no AI that can *talk* to a fan, answer questions naturally, and give bold predictions

**MatchMind 2026** solves this by putting a world-class AI soccer analyst in every fan's pocket.

---

## 🤖 Our AI / Technical Approach

### IBM AI Core: IBM Granite via watsonx.ai

MatchMind 2026 uses **IBM Granite 3.3 8B Instruct** (`ibm/granite-3-3-8b-instruct`) as its AI backbone, accessed through the `ibm-watsonx-ai` Python SDK. IBM Granite is the AI that powers two core features:

| Feature | How IBM Granite is Used |
|---|---|
| **AI Chat** | Granite processes fan questions with injected World Cup 2026 context (48 teams, groups, fixtures) and responds as an expert soccer analyst |
| **Match Predictions** | Granite receives structured team data and generates a rich JSON prediction — scoreline, probability, key factors, player to watch, tactical preview, and verdict |

### Architecture

```
┌──────────────────────────────────────────────────────┐
│                 Browser (Fan UI)                      │
│  ┌──────────┐  ┌─────────────┐  ┌─────────────────┐ │
│  │ AI Chat  │  │  Predictor  │  │  Group Explorer │ │
│  └────┬─────┘  └──────┬──────┘  └────────┬────────┘ │
└───────┼───────────────┼──────────────────┼───────────┘
        │               │                  │
        ▼               ▼                  ▼
┌──────────────────────────────────────────────────────┐
│              Flask REST API (app.py)                  │
│  POST /api/chat   POST /api/predict   GET /api/groups │
│                                                       │
│  World Cup 2026 Knowledge Base (JSON)                 │
│  ├── 48 teams (rankings, form, players, style)        │
│  ├── 12 groups (A–L)                                  │
│  └── 72 group stage fixtures                          │
└────────────────────┬─────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────┐
│           IBM watsonx.ai Platform                     │
│    ibm/granite-3-3-8b-instruct                       │
│    (Context-injected prompts + structured output)     │
└──────────────────────────────────────────────────────┘
```

### Tech Stack

| Layer | Technology |
|---|---|
| AI Model | IBM Granite 3.3 8B Instruct |
| AI Platform | IBM watsonx.ai (`ibm-watsonx-ai` SDK) |
| Backend | Python + Flask |
| Frontend | Vanilla HTML/CSS/JS (zero framework dependencies) |
| Data | Curated JSON knowledge base (offline-capable) |

---

## 🌟 Why This Matters for Soccer and the World Cup

The 2026 World Cup is a once-in-a-generation event for North America. With **48 teams and 5 billion expected viewers**, the demand for quality, accessible fan content is enormous — and AI is the only way to deliver it at scale.

**MatchMind 2026 matters because:**

1. **It democratizes expert analysis** — every fan, regardless of soccer knowledge, gets the same quality insights that analysts give TV networks
2. **It makes the expanded format navigable** — 12 groups and 104 matches is overwhelming; AI makes it digestible
3. **IBM Granite is the right tool** — IBM's enterprise-grade foundation model is fast, accurate, and deployable — ideal for a high-traffic World Cup platform
4. **It showcases AI as a fan engagement tool** — this is a proof of concept for how sports organizations, broadcasters, and fan platforms can use IBM AI to create richer experiences

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- IBM Cloud account (free tier works) with a watsonx.ai project

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/matchmind-2026.git
cd matchmind-2026
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure IBM Granite credentials
```bash
cp .env.example .env
```
Edit `.env` and fill in your IBM Cloud credentials:
```
WATSONX_API_KEY=your_api_key_here
WATSONX_PROJECT_ID=your_project_id_here
WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

> **Getting IBM credentials:**
> 1. Sign up at [cloud.ibm.com](https://cloud.ibm.com) (free)
> 2. Create a Watson Studio / watsonx.ai project
> 3. Generate an API key under **Manage → Access (IAM) → API Keys**
> 4. Copy your Project ID from the project settings page

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser
```
http://localhost:5000
```

> **Note:** The app runs in **Demo Mode** without IBM credentials — all features work with pre-written fallback responses so you can explore the UI immediately.

---

## 📁 Project Structure

```
matchmind-2026/
├── app.py                    # Flask backend + IBM Granite integration
├── requirements.txt          # Python dependencies
├── .env.example              # IBM credentials template
├── data/
│   ├── teams.json            # All 48 WC2026 teams with stats
│   ├── groups.json           # Groups A–L with team assignments
│   └── fixtures.json         # 72 group stage matches
├── prompts/
│   ├── chat_system.txt       # Granite chat system prompt
│   └── prediction_system.txt # Granite prediction system prompt
└── static/
    ├── index.html            # Single-page web app
    ├── style.css             # Premium dark-mode design
    └── app.js                # Frontend logic
```

---

## 🔌 API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/api/status` | GET | Check IBM Granite connection status |
| `/api/teams` | GET | All 48 teams sorted by FIFA ranking |
| `/api/groups` | GET | Group stage data with team details |
| `/api/team/:name` | GET | Details + fixtures for a specific team |
| `/api/chat` | POST | Send a message to the AI chat |
| `/api/predict` | POST | Generate a match prediction |

### Chat example
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Who are the favorites to win the 2026 World Cup?"}'
```

### Predict example
```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"team_a": "Brazil", "team_b": "Argentina"}'
```

---

## 👥 Team

Built for the IBM World Cup 2026 AI Hackathon.

---

## 📄 License

MIT
