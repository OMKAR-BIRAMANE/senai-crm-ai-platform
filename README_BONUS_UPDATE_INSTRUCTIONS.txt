Add this section to the bottom of your README.md:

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
