# Submission Checklist

## Required Deliverables

- [ ] Public GitHub repository
- [ ] README.md
- [ ] Architecture diagram
- [ ] Knowledge base markdown files
- [ ] ER diagram
- [ ] SQL schema
- [ ] OpenAPI spec
- [ ] Screen recording 5–10 minutes

## Must-Test Scenarios

- [ ] `msg_038` ransomware threat → Security Escalation, no auto-reply
- [ ] `msg_052` GDPR Article 20 → Compliance Ticket + Legal Flag
- [ ] `msg_056` chatbot misinformation → Refund policy retrieval + human review
- [ ] `msg_060` Bob SLA/legal escalation → Legal Flag + Human Escalation
- [ ] `msg_033` Karen public review threat → Senior Support + PR Escalation
- [ ] `msg_041` Alice pro-rata billing → Pricing policy retrieval

## Local Run Commands

Backend:

```bash
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload
```

Seed RAG:

```text
POST /rag/seed
```

Simulate stream:

```bash
python simulate_stream.py --speed 0.3
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Export OpenAPI:

```bash
cd backend
venv\Scripts\activate
python scripts/export_openapi.py
```

## Git Commands

```bash
git init
git add .
git commit -m "Initial backend ingestion and database setup"
git commit -m "Add RAG knowledge base and vector search"
git commit -m "Add Gemini classification and agent dry-run"
git commit -m "Add React dashboard and analytics"
git commit -m "Add documentation, OpenAPI, and submission assets"
git branch -M main
git remote add origin YOUR_GITHUB_REPO_URL
git push -u origin main
```
