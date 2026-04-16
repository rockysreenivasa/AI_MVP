---
title: MathMind AI
emoji: 🧮
colorFrom: blue
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
---

# 🧮 MathMind AI — MVP

AI-powered adaptive math tutor for **Grades 6–12**.  
Built with **Streamlit · FastAPI · Anthropic Claude · Supabase**.

---

## Architecture

```
Streamlit (localhost:8501)
    └── httpx calls → FastAPI (localhost:8000)
                          ├── Anthropic Claude API  (AI explanations + tests)
                          └── Supabase              (Auth + PostgreSQL)
```

---

## Quick Start

### 1. Clone & Install

```bash
git clone <repo-url>
cd mathmind
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Fill in the values in .env (see Environment Variables section below)
```

### 3. Set Up Supabase

1. Create a free project at [supabase.com](https://supabase.com)
2. Go to **SQL Editor** and run the scripts **in order**:
   - `database/01_schema.sql`
   - `database/02_rls.sql`
   - `database/03_seed.sql`
3. Copy your project URL and keys from **Settings → API**

### 4. Run the Backend

```bash
# From the mathmind/ root directory
uvicorn backend.main:app --reload --port 8000
```

Verify: open [http://localhost:8000/api/health](http://localhost:8000/api/health)  
You should see: `{"status": "ok"}`

### 5. Run the Frontend

```bash
# In a second terminal, from the mathmind/ root directory
streamlit run streamlit_app/app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Environment Variables

Create a `.env` file in the `mathmind/` root:

```bash
# Anthropic — get your key at console.anthropic.com
ANTHROPIC_API_KEY=sk-ant-...

# Supabase — from your project: Settings → API
SUPABASE_URL=https://xxxx.supabase.co
SUPABASE_ANON_KEY=eyJ...          # "anon" key (public)
SUPABASE_SERVICE_ROLE_KEY=eyJ...  # "service_role" key (secret — never expose to browser)

# FastAPI
ALLOWED_ORIGINS=http://localhost:8501
API_BASE_URL=http://localhost:8000
```

---

## Project Structure

```
mathmind/
├── .env.example
├── README.md
├── requirements.txt
│
├── streamlit_app/               # Frontend (Streamlit)
│   ├── app.py                   # Landing page + router
│   ├── pages/
│   │   ├── 1_Login.py           # Auth (login + signup)
│   │   ├── 2_Tutor.py           # Core learning flow
│   │   └── 3_Dashboard.py      # Badges + streak + history
│   └── utils/
│       ├── auth.py              # Supabase auth helpers
│       ├── api_client.py        # FastAPI HTTP client
│       └── state.py             # session_state helpers
│
├── backend/                     # API (FastAPI)
│   ├── main.py                  # App entry + CORS
│   ├── core/
│   │   ├── config.py            # Env var loading
│   │   └── auth.py              # JWT verification
│   ├── routers/
│   │   ├── explain.py           # POST /api/explain
│   │   ├── practice.py          # POST /api/practice
│   │   ├── test.py              # POST /api/test/*
│   │   └── badges.py            # GET/POST /api/badges
│   ├── services/
│   │   ├── claude_service.py    # Anthropic SDK wrapper
│   │   ├── supabase_service.py  # Supabase client wrapper
│   │   └── prompt_templates.py  # Grade-level prompts
│   └── models/                  # Pydantic request/response models
│
└── database/
    ├── 01_schema.sql            # Table definitions
    ├── 02_rls.sql               # Row Level Security
    ├── 03_seed.sql              # Badge definitions
    └── README.md
```

---

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/health` | Health check | None |
| POST | `/api/explain` | Stream grade-appropriate explanation | JWT |
| POST | `/api/practice` | Generate 3 practice problems | JWT |
| POST | `/api/test/generate` | Generate 5-question mini-test | JWT |
| POST | `/api/test/evaluate` | Evaluate answers + save result | JWT |
| GET | `/api/badges` | Get student's earned badges | JWT |
| POST | `/api/badges/check` | Check + award new badges | JWT |

Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Student Flow

```
Sign Up → Select Grade → Ask Question
    → Streamed Explanation
        → Practice Problems (3x)
            → Mini-Test (5 questions)
                ├── PASS (≥80%) → Badge Awarded → Dashboard
                └── FAIL (<80%) → See Feedback → Retry Test
```

---

## Badge System

| Badge | Emoji | Condition |
|-------|-------|-----------|
| First Try Champion | 🏆 | Pass your first test |
| Getting Started | 🚀 | Complete 5 sessions |
| Math Explorer | 🌟 | Complete 10 sessions |
| On Fire | 🔥 | 5-day streak |
| Perfect Score | 💯 | Score 100% on a test |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit 1.35+ |
| Backend | FastAPI + Uvicorn |
| AI | Anthropic Claude `claude-sonnet-4-6` |
| Database | Supabase (PostgreSQL + Auth + RLS) |
| HTTP Client | httpx (async-capable) |
| Validation | Pydantic v2 |

---

## Development Notes

- **Backend auto-reloads** on file changes with `--reload`
- **Streamlit auto-reloads** on file saves
- **JWT flow:** Supabase issues JWT on login → stored in `st.session_state` → sent as `Authorization: Bearer <token>` to FastAPI → FastAPI verifies via Supabase auth API
- **Streaming:** `/api/explain` uses FastAPI `StreamingResponse` + Anthropic streaming SDK → Streamlit renders chunks live
- **Service role key** is used by FastAPI only — bypasses RLS for server-side writes. Never expose to the browser.

---

## Phase 2 Roadmap (not in MVP)

- [ ] Re-engagement email nudges (SendGrid)
- [ ] LMS integration (Google Classroom, Canvas)
- [ ] Parent weekly report emails
- [ ] Adaptive ML difficulty engine
- [ ] Subscription/payment (Stripe)
- [ ] Mobile app
