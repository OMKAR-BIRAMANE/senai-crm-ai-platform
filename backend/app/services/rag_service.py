import os
import uuid
import chromadb
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv()

CHROMA_PATH = os.getenv("CHROMA_PATH", "./chroma_db")
KB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "kb")

client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(name="senai_kb")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


def read_kb_files():
    docs = []

    for filename in os.listdir(KB_PATH):
        if filename.endswith(".md"):
            path = os.path.join(KB_PATH, filename)

            with open(path, "r", encoding="utf-8") as f:
                docs.append({
                    "source_doc": filename,
                    "text": f.read()
                })

    return docs


def read_single_doc(filename: str):
    path = os.path.join(KB_PATH, filename)

    if not os.path.exists(path):
        return None

    with open(path, "r", encoding="utf-8") as f:
        return {
            "chunk_text": f.read(),
            "source_doc": filename,
            "distance": 0.0,
            "match_type": "keyword_boost"
        }


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 150):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


def seed_knowledge_base():
    docs = read_kb_files()

    existing = collection.count()

    if existing > 0:
        return {
            "status": "already_seeded",
            "chunks": existing
        }

    ids = []
    documents = []
    metadatas = []
    embeddings = []

    for doc in docs:
        chunks = chunk_text(doc["text"])

        for chunk in chunks:
            chunk_id = str(uuid.uuid4())
            ids.append(chunk_id)
            documents.append(chunk)
            metadatas.append({"source_doc": doc["source_doc"]})
            embeddings.append(embedding_model.encode(chunk).tolist())

    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings
    )

    return {
        "status": "seeded",
        "chunks": len(ids)
    }


def get_forced_docs(query: str):
    """
    Vector search is good, but CRM policy retrieval must be deterministic
    for legal, security, GDPR, refund, support, and escalation scenarios.
    This helper guarantees that must-have policy docs are included.
    """

    q = query.lower()
    forced = []

    if any(word in q for word in ["refund", "cancel", "billing", "prorated", "pro-rated"]):
        forced.append("refund_policy.md")

    if any(word in q for word in [
        "public review", "trustpilot", "g2", "capterra", "twitter",
        "reputation", "churn", "angry", "escalation"
    ]):
        forced.append("escalation_matrix.md")

    if any(word in q for word in ["gdpr", "article 20", "data portability", "data export"]):
        forced.append("compliance_faq.md")
        forced.append("escalation_matrix.md")

    if any(word in q for word in ["sla", "p0", "outage", "downtime", "rca", "root cause", "renewal"]):
        forced.append("sla_policy.md")
        forced.append("escalation_matrix.md")

    if any(word in q for word in ["password", "reset", "login", "account access", "authentication"]):
        forced.append("support_playbook.md")

    if any(word in q for word in ["api", "v1", "v2", "403", "endpoint", "header", "rate limit"]):
        forced.append("api_docs.md")

    if any(word in q for word in ["pricing", "discount", "non-profit", "nonprofit", "upgrade", "seats", "pro-rata"]):
        forced.append("pricing_policy.md")

    if any(word in q for word in ["hipaa", "baa", "soc 2", "compliance", "data residency"]):
        forced.append("compliance_faq.md")

    # Remove duplicates but keep order
    unique_docs = []
    for doc in forced:
        if doc not in unique_docs:
            unique_docs.append(doc)

    return unique_docs


def search_knowledge_base(query: str, top_k: int = 3):
    forced_docs = get_forced_docs(query)

    final_results = []

    # 1. Add keyword-boosted mandatory docs first
    for doc_name in forced_docs:
        doc = read_single_doc(doc_name)
        if doc:
            final_results.append(doc)

    # 2. Add semantic vector results
    try:
        query_embedding = embedding_model.encode(query).tolist()

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=max(top_k + 3, 6)
        )

        for i in range(len(results["documents"][0])):
            source_doc = results["metadatas"][0][i]["source_doc"]

            already_added = any(
                item["source_doc"] == source_doc
                for item in final_results
            )

            if not already_added:
                final_results.append({
                    "chunk_text": results["documents"][0][i],
                    "source_doc": source_doc,
                    "distance": results["distances"][0][i],
                    "match_type": "vector_search"
                })

    except Exception as e:
        print("Vector search failed:", str(e))

    # 3. Return only top_k results
    return final_results[:top_k]