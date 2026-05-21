# Additional Deliverable Test Commands

Run backend first:

```bash
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload
```

## Thread Summary

```text
GET http://127.0.0.1:8000/threads/karen.w@retail-co.com/summary
GET http://127.0.0.1:8000/threads/bob.jones@enterprise.net/summary
```

## Churn Risk

```text
GET http://127.0.0.1:8000/analytics/churn-risk
```

Expected:

Karen and Bob should appear as at-risk accounts.

## Human-in-the-Loop Training Data

```text
GET http://127.0.0.1:8000/training-data/approved-drafts
```

If no drafts are approved yet, count may be 0. After approving a draft through `/drafts/{id}/approve`, this endpoint will return examples.

## WebSocket

Use browser console:

```javascript
const ws = new WebSocket("ws://127.0.0.1:8000/ws/emails");
ws.onmessage = (event) => console.log(event.data);
```

## Docker Compose

From project root:

```bash
docker compose up --build
```
