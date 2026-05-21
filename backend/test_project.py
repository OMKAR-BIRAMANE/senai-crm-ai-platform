import os
import requests
from pathlib import Path

BASE_URL = "http://127.0.0.1:8000"
BACKEND_DIR = Path(__file__).resolve().parent
ROOT_DIR = BACKEND_DIR.parent

passed = 0
failed = 0


def check(name, condition, details=""):
    global passed, failed

    if condition:
        passed += 1
        print(f"✅ PASS: {name}")
    else:
        failed += 1
        print(f"❌ FAIL: {name}")
        if details:
            print(f"   Details: {details}")


def get_json(path):
    try:
        response = requests.get(f"{BASE_URL}{path}", timeout=20)
        return response.status_code, response.json()
    except Exception as e:
        return None, {"error": str(e)}


def post_json(path, payload=None):
    try:
        response = requests.post(f"{BASE_URL}{path}", json=payload, timeout=30)
        return response.status_code, response.json()
    except Exception as e:
        return None, {"error": str(e)}


def test_backend_root():
    status, data = get_json("/")
    check("Backend root endpoint", status == 200, data)
    check("Backend mentions Gemini", "Gemini" in str(data), data)


def test_dashboard_stats():
    status, data = get_json("/dashboard/stats")

    check("Dashboard stats endpoint", status == 200, data)
    check("Total emails = 60", data.get("total") == 60, data)
    check("Spam count exists", "spam" in data, data)
    check("Critical count exists", "critical" in data, data)
    check("Escalated count exists", "escalated" in data, data)


def test_email_listing():
    status, data = get_json("/dashboard/emails")

    check("Dashboard emails endpoint", status == 200, data)
    check("Email list has 60 records", isinstance(data, list) and len(data) == 60, f"length={len(data) if isinstance(data, list) else 'not list'}")

    if isinstance(data, list):
        ids = {email["message_id"]: email["id"] for email in data if "message_id" in email and "id" in email}
        needed = ["msg_038", "msg_052", "msg_056", "msg_060", "msg_033", "msg_041"]

        for msg in needed:
            check(f"{msg} exists in DB", msg in ids, ids)

        return ids

    return {}


def test_status_endpoint(ids):
    if "msg_060" not in ids:
        check("Status endpoint skipped", False, "msg_060 missing")
        return

    status, data = get_json(f"/api/status/{ids['msg_060']}")
    check("GET /api/status/{job_id}", status == 200, data)
    check("Status endpoint returns msg_060", data.get("message_id") == "msg_060", data)


def test_rag():
    tests = [
        ("refund public review", ["refund_policy.md", "escalation_matrix.md"]),
        ("GDPR Article 20 data export", ["compliance_faq.md", "escalation_matrix.md"]),
        ("SLA breach legal renewal hold", ["sla_policy.md", "escalation_matrix.md"]),
        ("pro-rata billing upgrade seats", ["pricing_policy.md"]),
        ("password reset login account access", ["support_playbook.md"]),
    ]

    for query, expected_docs in tests:
        status, data = get_json(f"/rag/search?q={requests.utils.quote(query)}")
        check(f"RAG search works for: {query}", status == 200, data)

        docs = []
        if isinstance(data, dict):
            docs = [r.get("source_doc") for r in data.get("results", [])]

        for doc in expected_docs:
            check(f"RAG expected doc {doc} for query '{query}'", doc in docs, f"Got docs: {docs}")


def test_agent_special_cases(ids):
    cases = [
        ("msg_038", "Ransomware threat", ["Security"]),
        ("msg_052", "GDPR request", ["Compliance", "Legal"]),
        ("msg_056", "Chatbot misinformation", ["Human", "Refund", "Escalation"]),
        ("msg_060", "Bob SLA legal escalation", ["Legal", "Escalation"]),
        ("msg_033", "Karen reputation crisis", ["Senior", "PR", "Escalation"]),
        ("msg_041", "Alice pro-rata billing", ["Auto", "Human", "Draft"]),
    ]

    for msg_id, label, expected_words in cases:
        if msg_id not in ids:
            check(f"{label} dry-run skipped", False, f"{msg_id} missing")
            continue

        status, data = post_json(f"/agent/dry-run/{ids[msg_id]}")
        check(f"Agent dry-run works: {label}", status == 200, data)

        final_action = str(data.get("final_action", ""))
        full_text = str(data)

        matched = any(word.lower() in full_text.lower() for word in expected_words)
        check(f"Agent decision sensible for {label}", matched, f"Final action: {final_action}")

        trace = data.get("reasoning_trace", [])
        check(f"Reasoning trace exists for {label}", isinstance(trace, list) and len(trace) > 0, data)

        rag_context = data.get("rag_context", [])
        check(f"RAG context exists for {label}", isinstance(rag_context, list) and len(rag_context) > 0, data)


def test_intelligence_endpoint():
    status, data = get_json("/intelligence/reputation?company=SenAI%20CRM")

    check("Web intelligence endpoint", status == 200, data)
    check("Web intelligence returns rating/summary", "rating" in str(data).lower() or "sentiment_summary" in str(data).lower(), data)


def test_audit_endpoint(ids):
    if "msg_060" not in ids:
        check("Audit endpoint skipped", False, "msg_060 missing")
        return

    status, data = get_json(f"/audit/email/{ids['msg_060']}")
    check("Audit endpoint works", status == 200, data)
    check("Audit response has audit_history", "audit_history" in data, data)


def test_openapi():
    status, data = get_json("/openapi.json")
    check("FastAPI OpenAPI endpoint", status == 200, "Cannot fetch /openapi.json")
    check("OpenAPI title exists", "SenAI" in str(data), data)


def test_deliverable_files():
    required_files = [
        ROOT_DIR / "README.md",
        ROOT_DIR / ".env.example",
        ROOT_DIR / "docs" / "architecture.md",
        ROOT_DIR / "docs" / "er_diagram.md",
        ROOT_DIR / "docs" / "schema.sql",
        ROOT_DIR / "docs" / "tradeoffs.md",
        ROOT_DIR / "docs" / "demo_script.md",
        BACKEND_DIR / "app" / "kb" / "pricing_policy.md",
        BACKEND_DIR / "app" / "kb" / "sla_policy.md",
        BACKEND_DIR / "app" / "kb" / "refund_policy.md",
        BACKEND_DIR / "app" / "kb" / "api_docs.md",
        BACKEND_DIR / "app" / "kb" / "compliance_faq.md",
        BACKEND_DIR / "app" / "kb" / "escalation_matrix.md",
        BACKEND_DIR / "app" / "kb" / "support_playbook.md",
    ]

    for file_path in required_files:
        check(f"Deliverable file exists: {file_path.name}", file_path.exists(), str(file_path))


def main():
    print("\n==============================")
    print("SenAI Project Full Test Runner")
    print("==============================\n")

    test_backend_root()
    test_dashboard_stats()

    ids = test_email_listing()

    test_status_endpoint(ids)
    test_rag()
    test_agent_special_cases(ids)
    test_intelligence_endpoint()
    test_audit_endpoint(ids)
    test_openapi()
    test_deliverable_files()

    print("\n==============================")
    print("TEST SUMMARY")
    print("==============================")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")

    if failed == 0:
        print("\n🎉 Everything looks good for submission.")
    else:
        print("\n⚠️ Some tests failed. Fix those before final submission.")


if __name__ == "__main__":
    main()