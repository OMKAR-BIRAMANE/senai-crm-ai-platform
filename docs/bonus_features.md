# Bonus / Additional Features

This project includes additional deliverables beyond the core requirements.

## 1. Email Thread Summarization

Endpoint:

```text
GET /threads/{contact_email}/summary
```

Purpose:

Provides a concise executive summary of the contact's thread, including latest status, urgency, negative messages, critical messages, and escalations.

## 2. Churn Risk Scoring

Endpoint:

```text
GET /analytics/churn-risk
```

Purpose:

Calculates a simple churn risk score using:

- Negative sentiment count
- High/Critical urgency
- Escalated status
- Refund/cancellation language
- Public review threats
- Legal language
- Renewal risk

This supports the at-risk accounts panel requested in the analytics dashboard.

## 3. Human-in-the-Loop Training Data Export

Endpoint:

```text
GET /training-data/approved-drafts
```

Purpose:

Exports approved drafts and their source emails as training pairs. These can be used later for prompt tuning, evaluation datasets, or supervised fine-tuning.

## 4. WebSocket Streaming

Endpoint:

```text
ws://127.0.0.1:8000/ws/emails
```

Purpose:

Pushes email count/latest-email updates to connected clients every few seconds. This is a lightweight real-time update mechanism.

## 5. Docker Compose Deployment

Files:

```text
docker-compose.yml
backend/Dockerfile
frontend/Dockerfile
```

Purpose:

Allows one-command local startup with:

```bash
docker compose up --build
```

## Notes

These bonus features are intentionally lightweight and demo-safe. The core value is to show extensible architecture and production thinking.
