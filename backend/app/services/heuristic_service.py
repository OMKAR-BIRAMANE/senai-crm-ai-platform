import html
import re

SPAM_KEYWORDS = [
    "seo", "front page of google", "nigerian prince", "inheritance",
    "lottery", "bank account", "processing fee", "cold outreach",
    "backlinks", "limited offer", "click here"
]

URGENCY_KEYWORDS = [
    "urgent", "p0", "legal", "lawsuit", "cease and desist",
    "ransomware", "breach", "gdpr", "refund", "public review",
    "trustpilot", "g2", "twitter", "critical", "immediately"
]

SECURITY_KEYWORDS = [
    "ransomware", "2 btc", "exfiltrated", "publish the data",
    "suspicious login", "unknown location", "valid credentials",
    "data breach", "dark web", "unauthorized access"
]

INTERNAL_DOMAINS = [
    "@internal.com",
    "@mycompany.com",
    "@ourplatform.com",
    "@github.com"
]

def clean_text(text: str) -> str:
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def calculate_priority(subject: str, body: str) -> int:
    text = f"{subject} {body}".lower()
    score = 0

    for word in URGENCY_KEYWORDS:
        if word in text:
            score += 20

    for word in SECURITY_KEYWORDS:
        if word in text:
            score += 40

    if "legal" in text or "gdpr" in text:
        score += 30

    return min(score, 100)

def run_heuristics(sender: str, subject: str, body: str) -> dict:
    subject = clean_text(subject)
    body = clean_text(body)
    text = f"{subject} {body}".lower()

    is_internal = any(sender.endswith(domain) for domain in INTERNAL_DOMAINS)
    is_spam = any(keyword in text for keyword in SPAM_KEYWORDS)
    is_security = any(keyword in text for keyword in SECURITY_KEYWORDS)

    urgency = "Low"
    if any(keyword in text for keyword in URGENCY_KEYWORDS):
        urgency = "High"
    if is_security or "p0" in text or "ransomware" in text:
        urgency = "Critical"

    category = "Other"
    if is_spam:
        category = "Spam"
    elif is_internal:
        category = "Internal"
    elif is_security:
        category = "Legal" if "ransomware" in text else "Other"

    return {
        "is_spam": is_spam,
        "is_internal": is_internal,
        "is_security": is_security,
        "urgency": urgency,
        "category": category,
        "priority_score": calculate_priority(subject, body)
    }