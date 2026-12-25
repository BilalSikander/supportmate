# 🤖 SupportMate AI

> **Intelligent Customer Support Chatbot & Lead Management System**

An AI-powered customer support platform that automates repetitive enquiries, answers questions using your own business documents via **Retrieval-Augmented Generation (RAG)**, and captures high-intent visitors as qualified leads — all from a clean, SaaS-style dashboard.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=flat&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![OpenAI](https://img.shields.io/badge/OpenAI-API-412991?style=flat&logo=openai&logoColor=white)](https://openai.com)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=flat&logo=bootstrap&logoColor=white)](https://getbootstrap.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Live Repo:** [github.com/BilalSikander/supportmate](https://github.com/BilalSikander/supportmate)

---

## ✨ Why SupportMate AI?

Small businesses lose customers every day to slow replies and missed enquiries. SupportMate AI gives you:

- ⚡ **Instant answers** to customer questions — 24/7
- 📚 **Answers grounded in your docs** (RAG) — not hallucinated
- 🎯 **Lead capture** automatically when visitors show interest
- 📊 **Analytics** to see what customers actually ask
- 🛠 **No-code admin** — upload a PDF, add an FAQ, done

Perfect for **clinics, schools, hotels, e-commerce stores, agencies, and service businesses** that want to scale support without scaling headcount.

---

## 🎯 Key Features

| Feature | Description |
|---------|-------------|
| 💬 **Interactive Chat Widget** | Clean messaging UI with user/assistant bubbles, suggested questions, and live typing |
| 📖 **RAG Document Q&A** | Upload PDFs / TXT / MD → auto-chunked, embedded, and retrieved as context for LLM answers |
| ❓ **FAQ Management** | CRUD FAQ panel with embedding-based matching and hit tracking |
| 🧠 **LLM Integration** | OpenAI GPT models with configurable instructions, similarity thresholds, and fallbacks |
| 🎣 **Smart Lead Capture** | Detects buying signals in conversation and prompts contact details |
| 📈 **Analytics Dashboard** | KPI cards, top FAQs, lead status breakdowns, conversation trends |
| 🗂 **Conversation History** | Every session and message persisted with source attribution |
| 🔐 **Admin Panel** | Authenticated dashboard for docs, FAQs, leads, settings |
| 🎨 **SaaS-style UI** | Navy sidebar, white topbar, light-grey workspace, blue CTAs — fully responsive |
| 🛡 **Graceful Fallbacks** | LLM down? Uses RAG chunks → FAQ answers → polite message. Never breaks |

---

## 🏗️ Architecture
┌───────────────────────────────────────────────────────────────┐
│ Frontend (Bootstrap 5) │
│ Chat Widget │ Admin Dashboard │ Analytics │ Settings │
└──────────────────────────┬────────────────────────────────────┘
│ HTTP / JSON API
┌──────────────────────────▼────────────────────────────────────┐
│ Flask Application │
│ ┌────────────┐ ┌──────────────┐ ┌────────────────────────┐│
│ │ Auth (Login│ │ Chat Routes │ │ Admin Routes ││
│ │ /Logout) │ │ /api/chat │ │ /dashboard /knowledge ││
│ └────────────┘ └──────┬───────┘ └────────────┬───────────┘│
└──────────────────────────┼───────────────────────┼────────────┘
│ │
┌──────────────────▼───────┐ ┌──────────▼──────────┐
│ RAG Pipeline │ │ SQLAlchemy ORM │
│ ┌────────────────────┐ │ │ Users, FAQs, Docs, │
│ │ 1. Chunk + Embed │ │ │ Conversations, │
│ │ 2. Cosine Search │ │ │ Messages, Leads │
│ │ 3. Top-K Retrieval │ │ └──────────┬──────────┘
│ └─────────┬──────────┘ │ │
└────────────┼─────────────┘ │
│ │
┌────────────▼─────────────┐ ┌──────────▼──────────┐
│ OpenAI (Chat + Embed) │ │ SQLite / MySQL / │
└──────────────────────────┘ │ PostgreSQL │
└─────────────────────┘

text

---

## 🧰 Tech Stack

**Backend** — Python 3.10+, Flask 3, Flask-SQLAlchemy, Flask-Login, OpenAI SDK, pypdf
**Frontend** — HTML5, CSS3, JavaScript, Bootstrap 5.3, Chart.js
**AI / ML** — OpenAI GPT-4o-mini (chat), text-embedding-3-small (embeddings), RAG
**Database** — SQLite (default) · MySQL · PostgreSQL
**Security** — Werkzeug password hashing, `.env` secret management, login-protected admin

---

## 🚀 Quick Start

### 1. Clone & install

```bash
git clone https://github.com/BilalSikander/supportmate.git
cd supportmate

python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
2. Configure environment
bash
cp .env.example .env
Edit .env:

env
SECRET_KEY=change-me-to-a-random-string
DATABASE_URL=sqlite:///supportmate.db
OPENAI_API_KEY=sk-your-openai-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
💡 No OpenAI key? No problem. SupportMate automatically falls back to
deterministic hash-based embeddings and a retrieval-only responder — so you
can still test the full chat + RAG pipeline offline.

3. Run
bash
python app.py
Open http://127.0.0.1:5000

Route	Purpose
/ or /chat	Public chat widget
/login	Admin login (default: admin / admin123)
/dashboard	KPIs, recent activity, message chart
/knowledge	Upload & manage documents
/faqs	Create / edit FAQs
/leads	Manage captured leads
/analytics	Insights & trends
/settings	Company name, greeting, fallback message
🎬 Try It in 60 Seconds
Login at /login with admin / admin123

Upload a doc — go to Knowledge Base → upload any PDF or TXT about your business (a menu, a price list, a policy doc)

Add an FAQ — go to FAQs → add 2–3 questions your customers usually ask

Open /chat and ask a question — watch the RAG pipeline return a grounded answer

Say "I'm interested" or "call me" — the lead capture form appears inline

Check /leads and /analytics to see the full loop

📁 Project Structure
text
supportmate/
├── app.py                  # Flask app factory
├── config.py               # Config from env
├── extensions.py           # db, login_manager
├── models.py               # SQLAlchemy models
├── requirements.txt
├── .env.example
├── services/
│   ├── llm.py              # OpenAI chat + embeddings (with fallback)
│   ├── rag.py              # Cosine search + FAQ matching
│   └── docs.py             # PDF/TXT extraction + chunking
├── routes/
│   ├── auth.py             # Login/logout
│   ├── chat.py             # Chat API + lead endpoint
│   └── admin.py            # Dashboard, KB, FAQs, leads, analytics
├── templates/              # Jinja2 templates (Bootstrap 5)
├── static/
│   ├── css/style.css       # SaaS UI theme
│   └── js/chat.js          # Chat widget logic
└── uploads/                # Uploaded documents
🧠 How the RAG Pipeline Works
text
User question
     │
     ▼
┌─────────────────┐
│  Generate       │
│  query embedding│
└────────┬────────┘
         │
         ▼
┌───────────────────────────────────┐
│  Cosine similarity search         │
│  ├── FAQ embeddings (short-circuit)│
│  └── Document chunks (top-K)      │
└────────┬──────────────────────────┘
         │
         ▼  (threshold filter)
┌───────────────────────────────────┐
│  Build context prompt             │
│  System + FAQ context + Doc chunks│
│  + last 20 messages               │
└────────┬──────────────────────────┘
         │
         ▼
┌───────────────────────────────────┐
│  LLM generates grounded reply     │
│  → includes [LEAD_INTEREST] tag   │
│    when buyer signal detected     │
└────────┬──────────────────────────┘
         │
         ▼
┌───────────────────────────────────┐
│  Save message + sources           │
│  Return to frontend               │
│  Show lead form if tag present    │
└───────────────────────────────────┘
Configurable knobs (in .env):

CHUNK_SIZE / CHUNK_OVERLAP — document chunking

TOP_K — retrieval depth

SIMILARITY_THRESHOLD — minimum match score

FAQ_THRESHOLD — FAQ match threshold (auto-answer above this)

🖼️ Screenshots
Replace with your own after first run — recommended: 1440×900, dark or light.

Chat Widget	Dashboard
https://docs/screenshots/chat.png	https://docs/screenshots/dashboard.png
Knowledge Base	Analytics
https://docs/screenshots/knowledge.png	https://docs/screenshots/analytics.png
🗺️ Roadmap
☑ RAG document Q&A
☑ FAQ management with semantic matching
☑ Lead capture via conversational cues
☑ Multi-turn conversation history
☑ Analytics dashboard
□ Multi-tenant workspaces
□ WhatsApp / Instagram DM channel integration
□ Voice input for chat
□ Export conversations (CSV / PDF)
□ Fine-tuned domain models
□ Docker + docker-compose deployment
🔒 Security Notes
Admin routes are protected by Flask-Login; the public chat is unauthenticated by design

Passwords hashed with Werkzeug (PBKDF2)

All API keys loaded from environment variables — never committed

Uploaded files stored with random UUID names; original name preserved only in metadata

Input length capped at 2000 chars/message; strict file extension allowlist

⚠️ Default admin credentials (admin / admin123) are for local development only. Change them before any public deployment.

🤝 Contributing
Contributions, issues, and feature requests are welcome!

Fork the repo

Create a feature branch (git checkout -b feature/amazing-feature)

Commit (git commit -m 'Add amazing feature')

Push (git push origin feature/amazing-feature)

Open a Pull Request

📄 License
This project is licensed under the MIT License — see the LICENSE file for details.

👨‍💻 Author
Bilal Sikander

https://img.shields.io/badge/GitHub-BilalSikander-181717?style=flat&logo=github

Built as a portfolio project to demonstrate full-stack AI application development —
Flask architecture, LLM integration, RAG pipelines, document processing, and
business workflow automation.

🙏 Acknowledgements
Flask · SQLAlchemy · OpenAI

Bootstrap 5 · Chart.js

Inspired by real-world support teams drowning in repetitive questions

⭐ If this project helped you, please give it a star! It helps others discover it.

text

---

## 2. LinkedIn Post

```text
🤖 I built an AI customer support chatbot that actually understands your business — and I'm sharing the code.

Meet SupportMate AI — a full-stack RAG-powered chatbot and lead management system.

Here's the problem it solves 👇

Most small businesses lose customers to slow replies. A visitor asks "Do you offer X?" at 11 PM. Nobody answers. They move on.

SupportMate AI fixes that with three things:

📖 Retrieval-Augmented Generation (RAG)
Upload a PDF, TXT, or MD — the system chunks it, embeds it, and retrieves relevant context whenever someone asks a question. Answers are grounded in YOUR documents, not hallucinated.

❓ Semantic FAQ matching
High-confidence FAQ matches auto-answer without even hitting the LLM (faster + cheaper + deterministic).

🎣 Conversational lead capture
When the bot detects interest ("price?", "demo?", "call me"), it prompts for contact details and saves the lead — no forms, no friction.

───────────────────────

🛠 What I actually built:

• Flask backend with clean blueprint architecture (auth / chat / admin)
• SQLAlchemy models — users, FAQs, documents, chunks, conversations, messages, leads
• OpenAI integration for chat + embeddings (with an offline hash-embedding fallback so it still works without an API key)
• PDF extraction, smart chunking with overlap, cosine similarity retrieval
• Admin dashboard: KB upload, FAQ CRUD, lead pipeline, analytics, settings
• Public chat widget with suggested questions, source attribution, and inline lead capture
• SaaS-style UI — navy sidebar, white topbar, light-grey workspace, blue CTAs — fully responsive

───────────────────────

💡 Interesting design decisions:

→ Multi-tier fallback chain — LLM fails? Use top RAG chunk. No chunks? Use FAQ answer. Nothing? Polite message + offer contact. Never a broken experience.

→ Staff can add a new FAQ and see it live in chat within seconds — embeddings reindex automatically.

→ Analytics surface unresolved conversations so you can identify FAQ gaps.

→ Everything works with SQLite, MySQL, or PostgreSQL — one env var.

───────────────────────

🧰 Tech stack:
Python · Flask · SQLAlchemy · OpenAI · RAG · Bootstrap 5 · Chart.js · SQLite / MySQL / PostgreSQL

───────────────────────

The repo is public and open source:

👉 https://github.com/BilalSikander/supportmate

───────────────────────

I'd love feedback from anyone working in AI, CX, or e-commerce — what would you add next?

Should I build:
1️⃣ Multi-channel (WhatsApp / Instagram DMs)?
2️⃣ A CRM integration?
3️⃣ Fine-tuned domain models?

Drop a comment 👇

#AI #Python #Flask #RAG #LLM #CustomerSupport #Chatbots #OpenAI #WebDevelopment #SaaS #OpenSource #BuildInPublic
