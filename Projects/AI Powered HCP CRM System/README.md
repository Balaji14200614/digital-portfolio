# AI-First CRM — HCP Module: Log Interaction Screen

An AI-first CRM module for pharma field representatives to log interactions
with Healthcare Professionals (HCPs), either through a **structured form**
or a **conversational AI chat interface** powered by a LangGraph agent.

## Architecture

```
hcp-crm/
├── backend/                 FastAPI + LangGraph + Groq + MySQL
│   ├── app/
│   │   ├── main.py          FastAPI app, CORS, router registration
│   │   ├── database.py      SQLAlchemy engine/session (MySQL via PyMySQL)
│   │   ├── models.py        ORM models (mirrors schema.sql)
│   │   ├── schemas.py       Pydantic request/response models
│   │   ├── routers/
│   │   │   ├── interactions.py   REST CRUD for the structured form
│   │   │   └── chat.py           Conversational endpoint -> LangGraph agent
│   │   └── agent/
│   │       ├── llm.py       Groq client (gemma2-9b-it, fallback llama-3.3-70b)
│   │       ├── tools.py     5 LangGraph tools (see below)
│   │       └── graph.py     StateGraph wiring agent <-> tools
│   ├── schema.sql           MySQL DDL — run this in MySQL Workbench
│   ├── requirements.txt
│   └── .env.example
└── frontend/                React + Redux Toolkit
    ├── src/
    │   ├── components/
    │   │   ├── LogInteractionForm.jsx   Structured form (left panel)
    │   │   └── AIAssistantChat.jsx      Chat interface (right panel)
    │   ├── store/            Redux slices (interaction, chat)
    │   └── api/api.js        Axios client
    └── package.json
```

## LangGraph Agent — Role & Tools

The agent (`backend/app/agent/graph.py`) is the reasoning engine behind the
chat panel. On every rep message it decides whether to answer directly or
call one of five tools, executes the tool via LangGraph's `ToolNode`, feeds
the result back to the LLM, and loops until it can give a final natural
-language reply. This lets a rep log an entire visit in one sentence.

**The 5 tools (`backend/app/agent/tools.py`):**

1. **`log_interaction`** *(required)* — Takes free-form text (e.g. a typed
   or transcribed voice note), sends it to the Groq LLM to extract
   structured fields (topics, sentiment, outcomes, follow-ups, attendees),
   then inserts a new row into `interactions`. Returns the new `interaction_id`.
2. **`edit_interaction`** *(required)* — Lets the rep correct/update a
   single field (e.g. "change interaction 12's sentiment to Positive") on
   an already-logged interaction, with a whitelist of editable fields.
3. **`search_hcp`** — Looks up an HCP by (partial) name so the agent can
   resolve `hcp_id` before logging, since the rep only types a name.
4. **`suggest_follow_ups`** — Asks the LLM to propose 2–4 concrete
   follow-up actions based on the logged topics/outcomes, and stores them
   in `follow_up_suggestions` for the rep to accept.
5. **`get_interaction_history`** — Pulls recent past interactions for an
   HCP so the agent has context (e.g. avoid repeating the same materials).

## Setup

### 1. Database (MySQL Workbench)
1. Open MySQL Workbench, connect to your local server.
2. Open `backend/schema.sql` and execute the whole script — it creates the
   `hcp_crm` database, all tables, and a little seed data.

### 2. Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# edit .env: set DB_PASSWORD and GROQ_API_KEY (create one at https://console.groq.com)
uvicorn app.main:app --reload --port 8000
```
API docs available at `http://localhost:8000/docs`.

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```
Visit `http://localhost:5173`.

## How the two logging paths work together

- **Structured form** (left panel) → `POST /interactions` → straight
  SQLAlchemy insert, no LLM involved. Best for reps who prefer clicking.
- **Chat** (right panel, "AI Assistant") → `POST /chat` → LangGraph agent
  → tools → same `interactions` table, tagged `source='chat'` and
  `created_by_agent=True` so you can distinguish how each row was created.

## Notes
- `Base.metadata.create_all()` in `main.py` will also auto-create any
  missing tables on startup, but `schema.sql` is the source of truth for
  Workbench users and includes the join tables and seed data.
- Swap `GROQ_MODEL` in `.env` to `llama-3.3-70b-versatile` if you want the
  larger model for extraction quality.
