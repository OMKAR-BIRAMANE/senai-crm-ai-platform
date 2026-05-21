from fastapi import APIRouter, Query
from datetime import datetime, timedelta

router = APIRouter(prefix="/intelligence", tags=["Web Intelligence"])

# Demo-safe mock/cached web intelligence provider.
# Production version should use async scraping, robots.txt checks, rate limiting,
# persistent cache storage, and graceful fallback if scraping fails.
MOCK_CACHE = {}

@router.get("/reputation")
def get_reputation_intelligence(company: str = Query("SenAI CRM")):
    now = datetime.utcnow()
    cached = MOCK_CACHE.get(company)

    if cached and cached["expires_at"] > now:
        return {
            "target_entity": company,
            "cached": True,
            "scraped_at": cached["scraped_at"],
            "expires_at": cached["expires_at"],
            "data": cached["data"]
        }

    data = {
        "source": "mock_reputation_provider",
        "rating": 4.4,
        "recent_review_count": 42,
        "sentiment_summary": (
            "Public sentiment is mixed. Positive reviews mention product quality and automation. "
            "Negative reviews recently mention slow support response and refund confusion."
        ),
        "common_complaint_themes": [
            "slow support response",
            "billing/refund confusion",
            "dashboard performance concerns"
        ],
        "competitor_snapshot": {
            "CompetitorX": {
                "rating": 4.6,
                "theme": "higher support satisfaction but more expensive enterprise pricing"
            }
        },
        "robots_txt_policy": (
            "Mock provider used for demo. Production implementation should check robots.txt before scraping."
        ),
        "graceful_degradation": (
            "If live scraping fails, the agent proceeds using cached/mock intelligence."
        )
    }

    MOCK_CACHE[company] = {
        "data": data,
        "scraped_at": now,
        "expires_at": now + timedelta(hours=6)
    }

    return {
        "target_entity": company,
        "cached": False,
        "scraped_at": now,
        "expires_at": now + timedelta(hours=6),
        "data": data
    }
