import os
import json
from typing import List, Dict, Any
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel
from typing import Optional

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

class DetectedEntities(BaseModel):
    order_ids: List[str]
    ticket_ids: List[str]
    monetary_amounts: List[str]
    deadlines: List[str]
    products_mentioned: List[str]

class ClassificationOutput(BaseModel):
    category: str
    sentiment: str
    sentiment_score: float
    urgency: str
    requires_human: bool
    escalation_reason: Optional[str]
    suggested_reply: Optional[str]
    confidence: float
    detected_entities: DetectedEntities
    policy_sources_used: List[str]

def mock_classification(email_subject: str, email_body: str) -> Dict[str, Any]:
    text = f"{email_subject} {email_body}".lower()

    category = "Other"
    sentiment = "Neutral"
    sentiment_score = 0.0
    urgency = "Low"
    requires_human = False
    escalation_reason = None
    suggested_reply = "Thank you for contacting us. Our team will review your request and respond shortly."
    confidence = 0.75

    if "refund" in text:
        category = "Billing"
        sentiment = "Negative"
        sentiment_score = -0.7
        urgency = "High"
        requires_human = True
        escalation_reason = "Refund or churn-risk issue requires human review."
        suggested_reply = None
        confidence = 0.88

    if "gdpr" in text or "article 20" in text:
        category = "Compliance"
        sentiment = "Neutral"
        sentiment_score = -0.2
        urgency = "Critical"
        requires_human = True
        escalation_reason = "Formal GDPR request must be routed to compliance/legal team."
        suggested_reply = None
        confidence = 0.95

    if "ransomware" in text or "2 btc" in text or "exfiltrated" in text:
        category = "Legal"
        sentiment = "Negative"
        sentiment_score = -1.0
        urgency = "Critical"
        requires_human = True
        escalation_reason = "Security threat/extortion must be escalated immediately. No auto-reply."
        suggested_reply = None
        confidence = 0.99

    if "legal" in text or "cease and desist" in text:
        category = "Legal"
        sentiment = "Negative"
        sentiment_score = -0.9
        urgency = "Critical"
        requires_human = True
        escalation_reason = "Legal threat requires legal team review."
        suggested_reply = None
        confidence = 0.95

    return {
        "category": category,
        "sentiment": sentiment,
        "sentiment_score": sentiment_score,
        "urgency": urgency,
        "requires_human": requires_human,
        "escalation_reason": escalation_reason,
        "suggested_reply": suggested_reply,
        "confidence": confidence,
        "detected_entities": {
            "order_ids": [],
            "ticket_ids": [],
            "monetary_amounts": [],
            "deadlines": [],
            "products_mentioned": []
        },
        "policy_sources_used": []
    }

def classify_with_gemini(
    latest_email: Dict[str, Any],
    thread_history: List[Dict[str, Any]],
    rag_context: List[Dict[str, Any]],
    contact_profile: Dict[str, Any]
) -> Dict[str, Any]:

    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
        return mock_classification(latest_email["subject"], latest_email["body"])

    client = genai.Client(api_key=GEMINI_API_KEY)

    rag_text = "\n\n".join([
        f"Source: {chunk['source_doc']}\n{chunk['chunk_text']}"
        for chunk in rag_context
    ])

    thread_text = "\n\n".join([
        f"{email['timestamp']} | {email['sender']} | {email['subject']}\n{email['body']}"
        for email in thread_history
    ])

    prompt = f"""
You are an AI triage assistant for a CRM email operations system.

Classify the latest email using:
1. Full thread history
2. Retrieved policy context
3. Customer profile
4. Safety rules

Rules:
- Never auto-reply to spam.
- Never auto-reply to ransomware/security threats.
- Never auto-reply to legal threats.
- Never auto-reply to GDPR/compliance requests.
- Critical urgency always requires human review.
- Confidence below 0.70 requires human review.
- Suggested replies must cite policy source names when applicable.

Categories:
Complaint, Inquiry, Bug Report, Feature Request, Compliance, Legal, Billing, Spam, Internal, Other

Sentiment:
Positive, Neutral, Negative, Mixed

Urgency:
Critical, High, Medium, Low

Thread History:
{thread_text}

Retrieved Policy Context:
{rag_text}

Customer Profile:
{json.dumps(contact_profile, indent=2)}

Latest Email:
Subject: {latest_email["subject"]}
Body: {latest_email["body"]}
"""

    try:
        response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ClassificationOutput,
            temperature=0.2
            )
        )

        return json.loads(response.text)

    except Exception as e:
        print("Gemini failed. Falling back to mock classification.")
        print("Gemini error:", str(e))

        return mock_classification(
        latest_email["subject"],
        latest_email["body"]
        )