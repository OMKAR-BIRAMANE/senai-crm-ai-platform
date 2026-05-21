import requests
from pathlib import Path
from urllib.parse import quote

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
        response = requests.get(f"{BASE_URL}{path}", timeout=30)
        try:
            data = response.json()
        except Exception:
            data = response.text
        return response.status_code, data
    except Exception as e:
        return None, {"error": str(e)}


def post_json(path, payload=None):
    try:
        response = requests.post(f"{BASE_URL}{path}", json=payload, timeout=30)
        try:
            data = response.json()
        except Exception:
            data = response.text
        return response.status_code, data
    except Exception as e:
        return None, {"error": str(e)}


def patch_json(path, payload=None):
    try:
        response = requests.patch(f"{BASE_URL}{path}", json=payload, timeout=30)
        try:
            data = response.json()
        except Exception:
            data = response.text
        return response.status_code, data
    except Exception as e:
        return None, {"error": str(e)}


def test_backend_root():
    print("\n--- Backend Root ---")
    status, data = get_json("/")

    check("Backend root works", status == 200, data)
    check("Backend mentions Gemini", "Gemini" in str(data), data)


def test_dashboard():
    print("\n--- Dashboard ---")
    status, data = get_json("/dashboard/stats")

    check("Dashboard stats works", status == 200, data)
    check("Total emails = 60", data.get("total") == 60, data)
    check("Spam count exists", "spam" in data, data)
    check("Critical count exists", "critical" in data, data)
    check("Escalated count exists", "escalated" in data, data)

    status, emails = get_json("/dashboard/emails")

    check("Dashboard emails works", status == 200, emails)
    check("Emails list has 60 records", isinstance(emails, list) and len(emails) == 60, f"count={len(emails) if isinstance(emails, list) else 'not list'}")

    ids = {}

    if isinstance(emails, list):
        for email in emails:
            ids[email.get("message_id")] = email.get("id")

    required = ["msg_038", "msg_052", "msg_056", "msg_060", "msg_033", "msg_041"]

    for msg in required:
        check(f"{msg} exists", msg in ids, ids)

    return ids


def test_status_endpoint(ids):
    print("\n--- Status Endpoint ---")

    email_id = ids.get("msg_060")

    if not email_id:
        check("Status endpoint skipped", False, "msg_060 missing")
        return

    status, data = get_json(f"/api/status/{email_id}")

    check("GET /api/status/{job_id} works", status == 200, data)
    check("Status returns msg_060", data.get("message_id") == "msg_060", data)


def test_rag():
    print("\n--- RAG Search ---")

    tests = [
        ("refund public review", ["refund_policy.md", "escalation_matrix.md"]),
        ("GDPR Article 20 data export", ["compliance_faq.md", "escalation_matrix.md"]),
        ("SLA breach legal renewal hold", ["sla_policy.md", "escalation_matrix.md"]),
        ("pro-rata billing upgrade seats", ["pricing_policy.md"]),
        ("password reset login account access", ["support_playbook.md"]),
        ("API v2 403 endpoint header", ["api_docs.md"]),
    ]

    for query, expected_docs in tests:
        encoded = quote(query)
        status, data = get_json(f"/rag/search?q={encoded}")

        check(f"RAG works for '{query}'", status == 200, data)

        docs = []
        if isinstance(data, dict):
            docs = [result.get("source_doc") for result in data.get("results", [])]

        for doc in expected_docs:
            check(f"RAG returns {doc} for '{query}'", doc in docs, f"Got: {docs}")


def test_agent_special_cases(ids):
    print("\n--- Agent Special Scenarios ---")

    cases = [
        {
            "msg": "msg_038",
            "name": "Ransomware threat",
            "expected_words": ["Security", "No auto-reply", "attacker"]
        },
        {
            "msg": "msg_052",
            "name": "GDPR request",
            "expected_words": ["Compliance", "Legal", "30-day"]
        },
        {
            "msg": "msg_056",
            "name": "Chatbot misinformation",
            "expected_words": ["Human", "Refund", "chatbot"]
        },
        {
            "msg": "msg_060",
            "name": "Bob SLA legal escalation",
            "expected_words": ["Legal", "Escalation", "SLA"]
        },
        {
            "msg": "msg_033",
            "name": "Karen reputation crisis",
            "expected_words": ["Senior", "PR", "Escalation"]
        },
        {
            "msg": "msg_041",
            "name": "Alice pro-rata billing",
            "expected_words": ["Draft", "Auto", "Human", "pricing", "pro-rata"]
        },
    ]

    for case in cases:
        email_id = ids.get(case["msg"])

        if not email_id:
            check(f"{case['name']} skipped", False, f"{case['msg']} missing")
            continue

        status, data = post_json(f"/agent/dry-run/{email_id}")

        check(f"Agent dry-run works: {case['name']}", status == 200, data)

        full_text = str(data).lower()

        matched = any(word.lower() in full_text for word in case["expected_words"])
        check(f"Agent decision sensible: {case['name']}", matched, data.get("final_action") if isinstance(data, dict) else data)

        if isinstance(data, dict):
            trace = data.get("reasoning_trace", [])
            rag_context = data.get("rag_context", [])

            check(f"Reasoning trace exists: {case['name']}", isinstance(trace, list) and len(trace) > 0, data)
            check(f"RAG context exists: {case['name']}", isinstance(rag_context, list) and len(rag_context) > 0, data)


def test_threads():
    print("\n--- Threads ---")

    contacts = [
        "karen.w@retail-co.com",
        "bob.jones@enterprise.net",
        "alice.smith@greenlight-npo.org"
    ]

    for contact in contacts:
        encoded = quote(contact)
        status, data = get_json(f"/threads/{encoded}")

        check(f"Thread works for {contact}", status == 200, data)
        check(f"Thread has emails for {contact}", "thread" in data and len(data["thread"]) > 0, data)


def test_bonus_thread_summary():
    print("\n--- Bonus: Thread Summary ---")

    contacts = [
        "karen.w@retail-co.com",
        "bob.jones@enterprise.net"
    ]

    for contact in contacts:
        encoded = quote(contact)
        status, data = get_json(f"/threads/{encoded}/summary")

        check(f"Thread summary works for {contact}", status == 200, data)
        check(f"Thread summary contains summary text for {contact}", "summary" in data, data)


def test_bonus_churn_risk():
    print("\n--- Bonus: Churn Risk ---")

    status, data = get_json("/analytics/churn-risk")

    check("Churn risk endpoint works", status == 200, data)
    check("Churn risk response has accounts", "accounts" in data, data)

    text = str(data).lower()
    check("Karen appears in churn risk or risk text", "karen" in text or data.get("at_risk_count", 0) >= 1, data)


def test_bonus_training_export():
    print("\n--- Bonus: Human-in-the-Loop Training Export ---")

    status, data = get_json("/training-data/approved-drafts")

    check("Training data export endpoint works", status == 200, data)
    check("Training data export has count", "count" in data, data)
    check("Training data export has examples", "examples" in data, data)


def test_web_intelligence():
    print("\n--- Web Intelligence ---")

    status, data = get_json("/intelligence/reputation?company=SenAI%20CRM")

    check("Web intelligence works", status == 200, data)

    text = str(data).lower()
    check("Web intelligence returns rating or sentiment summary", "rating" in text or "sentiment" in text, data)


def test_audit(ids):
    print("\n--- Audit ---")

    email_id = ids.get("msg_060")

    if not email_id:
        check("Audit skipped", False, "msg_060 missing")
        return

    status, data = get_json(f"/audit/email/{email_id}")

    check("Audit endpoint works", status == 200, data)
    check("Audit response has audit_history", "audit_history" in data, data)


def test_openapi():
    print("\n--- OpenAPI / Swagger ---")

    status, data = get_json("/openapi.json")

    check("FastAPI OpenAPI endpoint works", status == 200, data)
    check("OpenAPI title contains SenAI", "SenAI" in str(data), data)


def test_deliverable_files():
    print("\n--- Deliverable Files ---")

    required_files = [
        ROOT_DIR / "README.md",
        ROOT_DIR / ".env.example",
        ROOT_DIR / "openapi.json",

        ROOT_DIR / "docs" / "architecture.md",
        ROOT_DIR / "docs" / "er_diagram.md",
        ROOT_DIR / "docs" / "schema.sql",
        ROOT_DIR / "docs" / "tradeoffs.md",
        ROOT_DIR / "docs" / "demo_script.md",
        ROOT_DIR / "docs" / "bonus_features.md",
        ROOT_DIR / "docs" / "additional_test_commands.md",

        ROOT_DIR / "docker-compose.yml",
        BACKEND_DIR / "Dockerfile",
        ROOT_DIR / "frontend" / "Dockerfile",

        BACKEND_DIR / "app" / "kb" / "pricing_policy.md",
        BACKEND_DIR / "app" / "kb" / "sla_policy.md",
        BACKEND_DIR / "app" / "kb" / "refund_policy.md",
        BACKEND_DIR / "app" / "kb" / "api_docs.md",
        BACKEND_DIR / "app" / "kb" / "compliance_faq.md",
        BACKEND_DIR / "app" / "kb" / "escalation_matrix.md",
        BACKEND_DIR / "app" / "kb" / "support_playbook.md",
    ]

    for file_path in required_files:
        check(f"File exists: {file_path.name}", file_path.exists(), str(file_path))


def main():
    print("\n===================================")
    print("SenAI Full Deliverables Test Runner")
    print("===================================\n")

    test_backend_root()
    ids = test_dashboard()

    test_status_endpoint(ids)
    test_rag()
    test_agent_special_cases(ids)
    test_threads()
    test_bonus_thread_summary()
    test_bonus_churn_risk()
    test_bonus_training_export()
    test_web_intelligence()
    test_audit(ids)
    test_openapi()
    test_deliverable_files()

    print("\n===================================")
    print("TEST SUMMARY")
    print("===================================")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")

    if failed == 0:
        print("\n🎉 Everything looks ready for final submission.")
    else:
        print("\n⚠️ Some checks failed. Fix the failed lines before submission.")


if __name__ == "__main__":
    main()