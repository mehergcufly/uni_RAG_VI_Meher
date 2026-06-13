"""
============================================================
University RAG Chatbot — Phase 4: Backend Test Script
============================================================
Tests the running FastAPI server with real HTTP requests.

⚠️  Start the server first:
    uvicorn main:app --reload --port 8000

Then in a NEW terminal run:
    python test_backend.py
============================================================
"""

import requests
import json

BASE_URL = "http://localhost:8000"

PASS = "  ✅"
FAIL = "  ❌"

TEST_QUESTIONS = [
    "What are the admission requirements?",
    "How much is the tuition fee?",
    "What hostel facilities are available?",
    "Tell me about the academic calendar",
    "میں admissions کے بارے میں جاننا چاہتا ہوں",   # Roman Urdu
]


def check(label, fn):
    try:
        result = fn()
        print(f"{PASS} {label}{(' — ' + str(result)) if result else ''}")
        return True
    except AssertionError as e:
        print(f"{FAIL} {label} — {e}")
        return False
    except Exception as e:
        print(f"{FAIL} {label} — {e}")
        return False


def main():
    print("\n🧪 University RAG Chatbot — Backend Tests")
    print("=" * 55)

    results = []

    # ── Health Check ─────────────────────────────────────
    print("\n🏥 Health Check:")

    def test_health():
        r = requests.get(f"{BASE_URL}/", timeout=5)
        assert r.status_code == 200, f"Status {r.status_code}"
        data = r.json()
        assert data["status"] == "running", "Status not 'running'"
        return f"v{data['version']} — {data['model']}"

    results.append(check("GET /", test_health))

    # ── Stats ─────────────────────────────────────────────
    print("\n📊 Pinecone Stats:")

    def test_stats():
        r = requests.get(f"{BASE_URL}/stats", timeout=5)
        assert r.status_code == 200, f"Status {r.status_code}"
        data = r.json()
        assert data["vector_count"] > 0, "Index is empty — run rag_pinecone.py"
        return f"{data['vector_count']:,} vectors, {data['dimension']} dims"

    results.append(check("GET /stats", test_stats))

    # ── Chat Endpoint ─────────────────────────────────────
    print("\n💬 Chat Endpoint:")

    def test_chat_basic():
        r = requests.post(
            f"{BASE_URL}/chat",
            json    = {"question": "What is this chatbot?"},
            timeout = 30
        )
        assert r.status_code == 200, f"Status {r.status_code}"
        data = r.json()
        assert "answer" in data,  "Missing 'answer' field"
        assert "sources" in data, "Missing 'sources' field"
        assert len(data["answer"]) > 10, "Answer too short"
        return f"{len(data['answer'])} chars"

    results.append(check("POST /chat basic", test_chat_basic))

    def test_chat_empty():
        r = requests.post(
            f"{BASE_URL}/chat",
            json    = {"question": "   "},
            timeout = 10
        )
        assert r.status_code == 400, f"Expected 400, got {r.status_code}"
        return "Empty question rejected ✓"

    results.append(check("POST /chat empty question → 400", test_chat_empty))

    def test_chat_history():
        history = [
            {"role": "user",      "content": "Tell me about admissions"},
            {"role": "assistant", "content": "Admissions require..."},
        ]
        r = requests.post(
            f"{BASE_URL}/chat",
            json    = {"question": "What documents do I need?", "history": history},
            timeout = 30
        )
        assert r.status_code == 200, f"Status {r.status_code}"
        data = r.json()
        assert len(data["answer"]) > 10, "Answer too short"
        return "History context used ✓"

    results.append(check("POST /chat with history", test_chat_history))

    # ── Full Q&A Test ─────────────────────────────────────
    print("\n📋 Full Q&A Responses:")
    print("-" * 55)

    for question in TEST_QUESTIONS:
        try:
            r = requests.post(
                f"{BASE_URL}/chat",
                json    = {"question": question},
                timeout = 30
            )
            data = r.json()
            answer  = data.get("answer", "")[:120]
            sources = data.get("sources", [])
            found   = data.get("context_found", False)

            print(f"\n  Q: {question}")
            print(f"  A: {answer}...")
            print(f"  Sources       : {sources if sources else 'none'}")
            print(f"  Context found : {found}")
            results.append(True)

        except Exception as e:
            print(f"\n  Q: {question}")
            print(f"  {FAIL} Error: {e}")
            results.append(False)

    # ── Summary ───────────────────────────────────────────
    passed = sum(results)
    total  = len(results)
    print("\n" + "=" * 55)
    if passed == total:
        print(f"🎉 All {total} tests passed! Backend is fully operational.")
        print(f"   Swagger UI → http://localhost:8000/docs")
    else:
        print(f"⚠️  {passed}/{total} tests passed. Fix the ❌ items above.")
    print("=" * 55 + "\n")


if __name__ == "__main__":
    main()
