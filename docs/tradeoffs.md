# Architecture Decisions and Trade-offs

## Backend: FastAPI

FastAPI was chosen because it provides strong request validation through Pydantic, automatic Swagger/OpenAPI generation, async support, and fast development speed.

## Database: SQLite for Demo, PostgreSQL for Production

SQLite was selected for the take-home submission because it is simple to run without external setup. In production, PostgreSQL would be preferred for concurrency, JSONB support, richer indexing, and pgvector.

## Vector Store: ChromaDB

ChromaDB was selected because it is local, free, easy to seed, and provides fast top-k vector search suitable for this assessment. In production, pgvector, Weaviate, or Pinecone could be used depending on scale and operational requirements.

## Embeddings: Sentence Transformers

`all-MiniLM-L6-v2` was selected because it is free, local, and fast. This avoids paid embedding APIs and keeps the project reproducible.

## LLM: Gemini API with Mock Fallback

Gemini was selected as a free/low-cost LLM option. The system includes a mock fallback because free APIs can hit rate limits. This keeps ingestion reliable during demos.

## Web Intelligence: Mock/Cached Provider

Live scraping can be brittle and must respect robots.txt. For demo reliability, a mock cached reputation provider is used. The service interface is designed so a production async scraper can replace it later.

## Error Handling

The system returns structured error envelopes for important endpoints and blocks unsafe replies for spam, legal, and critical security emails.

## Known Limitations

- The frontend is a clean MVP, not a full enterprise CRM.
- Web intelligence is mocked for reliability.
- SQLite is not ideal for high-concurrency production.
- Email sending is simulated by marking responses as sent.
- Authentication and role-based access control are not implemented.
