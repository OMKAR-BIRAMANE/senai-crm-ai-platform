# Query and Performance Notes

## Thread Retrieval

Endpoint:

```text
GET /threads/{contact_email}
```

Indexes used:

```sql
CREATE INDEX idx_emails_sender ON emails(sender);
CREATE INDEX idx_emails_sender_timestamp ON emails(sender, timestamp);
```

Expected behavior:

- Retrieves all emails for a contact ordered by timestamp.
- Designed to return thread history efficiently for small to medium CRM threads.

## Sentiment Trend

Endpoint:

```text
GET /analytics/sentiment-trend
```

Indexes used:

```sql
CREATE INDEX idx_emails_timestamp ON emails(timestamp);
CREATE INDEX idx_emails_sender_timestamp ON emails(sender, timestamp);
```

Expected behavior:

- Supports sender-level and global trend queries.
- For production, a materialized analytics table could be added.

## RAG Similarity Search

Endpoint:

```text
GET /rag/search?q=...
```

Vector DB:

```text
ChromaDB + Sentence Transformers all-MiniLM-L6-v2
```

Expected behavior:

- Returns top-3 chunks.
- Local vector retrieval is fast for the small assessment KB.
- For larger corpora, use pgvector/Weaviate/Pinecone with monitoring.
