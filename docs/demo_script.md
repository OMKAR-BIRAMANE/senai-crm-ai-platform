# Demo Recording Script

Target length: 5–10 minutes.

## 1. Introduction

Say:

"This is an Agentic CRM Intelligence Platform. It ingests emails, validates and deduplicates them, groups them by thread, applies fast heuristic filtering, retrieves internal policy context using RAG, classifies emails with Gemini, and runs an autonomous triage agent that can draft, escalate, flag legal, create tickets, or ignore emails."

## 2. Show Backend and Swagger

Open:

```text
http://127.0.0.1:8000/docs
```

Show:

- POST /api/ingest
- GET /api/status/{job_id}
- GET /dashboard/stats
- GET /rag/search
- POST /agent/dry-run/{email_id}
- GET /intelligence/reputation
- GET /audit/{entity_type}/{entity_id}

## 3. Show Email Stream

Run:

```bash
python simulate_stream.py --speed 0.3
```

Then show:

```text
http://127.0.0.1:8000/dashboard/stats
```

Expected:

```text
total = 60
```

## 4. Show RAG Retrieval

Use:

```text
GET /rag/search?q=refund public review
GET /rag/search?q=SLA breach legal renewal hold
GET /rag/search?q=GDPR Article 20 data export
```

## 5. Show Bob Escalation

Run:

```text
POST /agent/dry-run/60
```

Explain:

- Agent recognizes SLA breach.
- Agent recognizes legal threat.
- Agent retrieves SLA/escalation policy.
- Agent flags legal.
- Agent escalates to human.
- Agent drafts holding response.

## 6. Show GDPR

Run:

```text
POST /agent/dry-run/52
```

Explain:

- GDPR Article 20 detected.
- Compliance/legal escalation created.
- 30-day statutory window cited.
- No generic auto-reply.

## 7. Show Ransomware

Run:

```text
POST /agent/dry-run/38
```

Explain:

- Critical security threat.
- No auto-reply.
- Escalation to security.

## 8. Show Karen Reputation Crisis

Run:

```text
POST /agent/dry-run/33
GET /intelligence/reputation?company=SenAI%20CRM
```

Explain:

- Public review threat detected.
- Web intelligence/cached reputation context available.
- Escalated to senior support and PR.

## 9. Show Frontend

Open:

```text
http://localhost:5173
```

Show:

- Stats cards
- Mission Control Inbox
- Dry Run button
- Agent Reasoning Trace
- RAG Context
- Analytics charts

## 10. Closing

Say:

"The implementation focuses on production-style architecture, traceable agent decisions, RAG-grounded responses, safe escalation rules, and documented trade-offs."
