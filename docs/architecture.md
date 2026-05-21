# Architecture Diagram

```mermaid
flowchart TD
    A[Email Dataset / Incoming Email] --> B[POST /api/ingest]
    B --> C[Schema Validation]
    C --> D[Deduplication by message_id]
    D --> E[Thread Linking]
    E --> F[Heuristic Pre-filter]

    F -->|Spam| G[Ignore / No Auto Reply]
    F -->|Internal| H[Internal Inbox]
    F -->|Security Critical| I[Security Escalation]
    F -->|Normal Email| J[RAG Retrieval]

    J --> K[Knowledge Base Markdown Files]
    K --> L[Sentence Transformer Embeddings]
    L --> M[ChromaDB Vector Store]
    M --> J

    J --> N[Gemini LLM Classification]
    N --> O[Autonomous Triage Agent]

    O --> P[Agent Tools]
    P --> P1[Search KB]
    P --> P2[Get Thread History]
    P --> P3[Get Contact Profile]
    P --> P4[Check Account Status]
    P --> P5[Draft Reply]
    P --> P6[Escalate / Legal Flag / Ticket]

    O --> Q[Web Intelligence Service]
    Q --> R[Cached Reputation Summary]

    O --> S[(SQLite Database)]
    S --> T[Audit Log]
    S --> U[FastAPI APIs]
    U --> V[React Dashboard]

    V --> W[Mission Control Inbox]
    V --> X[Thread Workspace]
    V --> Y[Analytics Dashboard]
```

## Flow Explanation

1. Emails are streamed from `email-data-advanced.json`.
2. FastAPI validates every payload.
3. Duplicate `message_id` values are handled idempotently.
4. Emails are linked to an existing thread or a new thread is created.
5. A fast heuristic layer detects spam, internal emails, security threats, legal terms, and urgency.
6. Non-spam/non-internal emails are enriched with RAG context from the internal knowledge base.
7. Gemini classifies the email into category, sentiment, urgency, confidence, and detected entities.
8. The autonomous agent creates a reasoning trace and decides whether to draft, escalate, flag legal, create a ticket, or ignore.
9. Results are stored in SQLite and displayed in the React dashboard.
