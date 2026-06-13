# 🎓 University RAG Chatbot — Phase 1: Environment Setup

## What This Phase Covers
- Python virtual environment setup
- All required Python packages
- Node.js frontend dependencies
- `.env` file configuration
- `.gitignore` setup

---

## Prerequisites (Install These First)

| Tool | Version | Download |
|------|---------|----------|
| Python | 3.10+ | https://python.org |
| Node.js | 18+ | https://nodejs.org |
| VS Code | Latest | https://code.visualstudio.com |
| Git | Latest | https://git-scm.com |

Also create free accounts at:
- **Pinecone** → https://pinecone.io (for Vector DB)
- **Google AI Studio** → https://aistudio.google.com (for Gemini API key)

---

## Step-by-Step Setup

### Step 1 — Create Project Folder
```bash
mkdir uni_chatbot
cd uni_chatbot
```

### Step 2 — Python Virtual Environment
```bash
python -m venv .venv

# Activate on Windows:
.venv\Scripts\activate

# Activate on Mac/Linux:
source .venv/bin/activate
```

### Step 3 — Install Python Packages
```bash
pip install -r requirements.txt
```

### Step 4 — Setup Environment Variables
Copy `.env.example` to `.env` and fill in your API keys:
```bash
cp .env.example .env
```

### Step 5 — Verify Setup
```bash
python verify_setup.py
```

---

## Project Structure After Phase 1

```
uni_chatbot/
├── .venv/                  ← virtual environment (don't commit)
├── pdfs/                   ← put university PDFs here (Phase 2)
├── .env                    ← your secret API keys (don't commit!)
├── .env.example            ← template for .env
├── .gitignore              ← keeps secrets out of Git
├── requirements.txt        ← all Python dependencies
└── verify_setup.py         ← checks everything is working
```

---

## ⚠️ Important Security Rules

1. **NEVER** push `.env` to GitHub
2. **NEVER** share your API keys with anyone
3. Always check `.gitignore` is working before `git push`

---

## Next Phase
➡️ **Phase 2: Data Collection** — PDF processing & web scraping
