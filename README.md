# SenAI Agentic CRM Intelligence Platform

AI-powered CRM email operations system for autonomous inbox monitoring, triage, RAG-grounded classification, escalation handling, and real-time dashboard insights.

## Project Overview

This system ingests a stream of customer emails, validates and deduplicates messages, groups them into threads, applies fast heuristic triage, retrieves internal policy context using RAG, classifies emails with Gemini, and runs an autonomous triage agent that produces a structured reasoning trace.

The system is designed around safety-first CRM automation: spam, legal threats, GDPR requests, ransomware threats, and critical security incidents are never blindly auto-replied to.

## Features Implemented

- Email ingestion API
- JSON schema validation
- Duplicate `message_id` handling
- Thread linking
- Priority scoring
- Spam detection
- Internal email routing
- Security threat detection
- Gemini LLM classification with mock fallback
- RAG search over internal policy documents
- ChromaDB vector store
- Free local embeddings with Sentence Transformers
- Agent dry-run mode
- Thought → Action → Observation → Next reasoning trace
- Dashboard stats
- React Mission Control inbox
- RAG context panel
- Analytics charts
- Mock/cached web intelligence endpoint
- Audit log endpoint
- OpenAPI export support

## Tech Stack

### Backend

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Gemini API
- Sentence Transformers
- ChromaDB

### Frontend

- React
- Vite
- Axios
- Recharts

## Why Gemini?

Gemini was selected because it is available as a free/low-cost API option and supports structured LLM workflows. The system also includes a mock fallback so ingestion does not break if the free quota is exceeded.

## Folder Structure

```text
senai-crm-ai-platform/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── services/
│   │   ├── kb/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── email-data-advanced.json
│   ├── simulate_stream.py
│   └── requirements.txt
├── frontend/
│   └── src/
├── docs/
│   ├── architecture.md
│   ├── er_diagram.md
│   ├── schema.sql
│   ├── tradeoffs.md
│   ├── query_benchmarks.md
│   └── demo_script.md
├── openapi.json
└── README.md
```

## Environment Variables

Create `backend/.env`:

```env
DATABASE_URL=sqlite:///./senai_crm.db
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
CHROMA_PATH=./chroma_db
LLM_PROVIDER=gemini
WEB_INTELLIGENCE_MODE=mock
```

## Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

## Seed the RAG Knowledge Base

Use Swagger:

```text
POST /rag/seed
```

## Run Email Simulation

```bash
cd backend
venv\Scripts\activate
python simulate_stream.py --speed 0.3
```

Expected dashboard stats after ingestion:

```json
{
  "total": 60,
  "pending": 28,
  "replied": 0,
  "escalated": 22,
  "critical": 9,
  "spam": 4
}
```

## Frontend Setup

```bash
cd frontend
npm install
npm install axios recharts
npm run dev
```

Open:

```text
http://localhost:5173
```

## Important API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/ingest` | Ingest email |
| GET | `/api/status/{job_id}` | Check job/email status |
| GET | `/dashboard/stats` | Dashboard counts |
| GET | `/dashboard/emails` | List all emails |
| GET | `/threads/{contact_email}` | Full contact thread |
| GET | `/rag/search?q=...` | Debug RAG search |
| POST | `/agent/dry-run/{email_id}` | Agent dry run |
| GET | `/analytics/sentiment-trend` | Sentiment chart data |
| GET | `/analytics/category-breakdown` | Category chart data |
| GET | `/intelligence/reputation` | Mock/cached public reputation |
| GET | `/audit/{entity_type}/{entity_id}` | Audit history |
| GET | `/contacts/{email}` | Contact profile |
| PATCH | `/contacts/{email}/status` | Update contact status |
| PATCH | `/drafts/{id}` | Edit draft |
| POST | `/drafts/{id}/approve` | Approve/send draft |
| POST | `/respond/{email_id}` | Record manual reply |

## RAG Knowledge Base

The system uses the following markdown policy documents:

- `pricing_policy.md`
- `sla_policy.md`
- `refund_policy.md`
- `api_docs.md`
- `compliance_faq.md`
- `escalation_matrix.md`
- `support_playbook.md`

Documents are chunked and embedded using Sentence Transformers, then stored in ChromaDB. The top relevant chunks are injected into the LLM/agent context.

## Agent Design

The agent follows a ReAct-style structure:

```text
Thought → Action → Observation → Next
```

Safety rules:

- Never auto-reply to ransomware.
- Never auto-reply to legal threats.
- Never auto-reply to GDPR requests.
- Never auto-reply to spam.
- Escalate all Critical urgency emails.
- Confidence below 0.70 requires human review.

## Special Scenarios

### Bob SLA Legal Escalation

`msg_060` is detected as SLA/legal escalation. The agent retrieves SLA policy, recognizes legal risk, drafts a holding response, and escalates to legal/human review.

### GDPR Data Portability

`msg_052` is detected as a GDPR Article 20 request. The agent creates a compliance/legal escalation and cites the 30-day response window.

### Ransomware Threat

`msg_038` is detected as a critical security threat and escalated immediately. No auto-reply is sent.

### Karen Reputation Crisis

`msg_033` is detected as a public review threat. The agent uses refund/escalation context and reputation intelligence to escalate to senior support and PR.

### Alice Pro-rata Billing

`msg_041` retrieves pricing policy and references pro-rata billing for mid-cycle upgrades.

### Chatbot Misinformation

`msg_056` retrieves refund policy, recognizes chatbot discrepancy, and escalates for human review without admitting legal liability.

## Architecture Diagram

See:

```text
docs/architecture.md
```

## ER Diagram and SQL Schema

See:

```text
docs/er_diagram.md
docs/schema.sql
```

## OpenAPI Spec

Export with:

```bash
cd backend
venv\Scripts\activate
python scripts/export_openapi.py
```

This creates:

```text
backend/openapi.json
```

Copy it to the project root before submission if desired.

## Known Limitations

- SQLite is used for demo simplicity; PostgreSQL is recommended for production.
- Web intelligence is mocked/cached for demo reliability.
- Actual email sending is simulated by updating status and audit logs.
- Authentication and RBAC are not implemented.
- Free Gemini quota can rate-limit; mock fallback ensures stability.

## Demo Recording

See:

```text
docs/demo_script.md
```

Recommended walkthrough:

1. Start backend.
2. Seed RAG.
3. Replay email stream.
4. Show dashboard stats.
5. Show RAG search.
6. Show Bob dry-run.
7. Show Karen dry-run and reputation endpoint.
8. Show GDPR dry-run.
9. Show ransomware dry-run.
10. Show frontend dashboard and analytics.

## Submission Checklist

- GitHub repo
- README.md
- Architecture diagram
- ER diagram
- SQL schema
- Knowledge base files
- OpenAPI spec
- 5–10 minute screen recording
## Bonus Features

The project also includes optional bonus features:

- Email thread summarization
- Churn risk scoring
- Human-in-the-loop training data export
- WebSocket update stream
- Docker Compose deployment

See:

docs/bonus_features.md

Bonus endpoints:

GET /threads/{contact_email}/summary
GET /analytics/churn-risk
GET /training-data/approved-drafts
WS  /ws/emails

Docker startup:

docker compose up --build
