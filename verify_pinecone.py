"""
============================================================
University RAG Chatbot — Phase 3: Pinecone Verification
============================================================
Run after rag_pinecone.py to confirm the index is working
correctly with live queries.

Usage:
    python verify_pinecone.py
============================================================
"""

import os
from dotenv import load_dotenv
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer

load_dotenv()

PINECONE_API_KEY = os.getenv("APP_PINECONE_API_KEY")
PINECONE_INDEX   = os.getenv("APP_PINECONE_INDEX", "uni-chatbot")
EMBEDDING_MODEL  = "all-MiniLM-L6-v2"

TEST_QUERIES = [
    "What are the admission requirements?",
    "How much is the tuition fee?",
    "What courses are offered?",
    "Tell me about hostel facilities",
    "When does the semester start?",
]

PASS = "  ✅"
FAIL = "  ❌"


def check(label, fn):
    try:
        result = fn()
        print(f"{PASS} {label}{(' — ' + str(result)) if result else ''}")
        return True
    except Exception as e:
        print(f"{FAIL} {label} — {e}")
        return False


def main():
    print("\n🔍 University RAG Chatbot — Pinecone Verification")
    print("=" * 55)

    results = []

    # Connection check
    print("\n☁️  Pinecone Connection:")

    def connect():
        pc = Pinecone(api_key=PINECONE_API_KEY)
        return pc

    pc = None
    try:
        pc = Pinecone(api_key=PINECONE_API_KEY)
        print(f"{PASS} Connected to Pinecone")
        results.append(True)
    except Exception as e:
        print(f"{FAIL} Connection failed — {e}")
        results.append(False)
        return

    # Index exists
    def check_index():
        indexes = [i.name for i in pc.list_indexes()]
        assert PINECONE_INDEX in indexes, f"Index '{PINECONE_INDEX}' not found"
        return PINECONE_INDEX

    results.append(check("Index exists", check_index))

    # Vector count
    index = pc.Index(PINECONE_INDEX)

    def check_vectors():
        stats = index.describe_index_stats()
        count = stats.total_vector_count
        assert count > 0, "Index is empty — run rag_pinecone.py first"
        return f"{count:,} vectors"

    results.append(check("Vectors uploaded", check_vectors))

    # Index dimensions
    def check_dims():
        stats = index.describe_index_stats()
        dim = stats.dimension
        assert dim == 384, f"Expected 384 dimensions, got {dim}"
        return f"{dim} dimensions ✓"

    results.append(check("Embedding dimensions (384)", check_dims))

    # Load embedding model
    print("\n🔢 Embedding Model:")
    model = None
    try:
        model = SentenceTransformer("all-MiniLM-L6-v2")
        print(f"{PASS} {EMBEDDING_MODEL} loaded")
        results.append(True)
    except Exception as e:
        print(f"{FAIL} Model load failed — {e}")
        results.append(False)
        return

    # Live query tests
    print("\n🧪 Live Query Tests (top-3 results each):")
    print("-" * 55)

    for query in TEST_QUERIES:
        try:
            vec     = model.encode([query]).tolist()[0]
            res     = index.query(vector=vec, top_k=3, include_metadata=True)
            matches = res.matches

            if not matches:
                print(f"{FAIL} '{query}' — no results")
                results.append(False)
                continue

            top     = matches[0]
            score   = top.score
            source  = top.metadata.get("source", "unknown")
            snippet = top.metadata.get("text", "")[:80]

            print(f"{PASS} '{query}'")
            print(f"       Score  : {score:.3f}")
            print(f"       Source : {source}")
            print(f"       Text   : {snippet}...")
            print()
            results.append(True)

        except Exception as e:
            print(f"{FAIL} '{query}' — {e}")
            results.append(False)

    # Summary
    passed = sum(results)
    total  = len(results)
    print("=" * 55)
    if passed == total:
        print(f"🎉 All {total} checks passed! RAG pipeline is fully operational.")
        print("   Pinecone is ready to serve queries for Phase 4 backend.")
    else:
        print(f"⚠️  {passed}/{total} checks passed. Fix the ❌ items above.")
    print("=" * 55 + "\n")


if __name__ == "__main__":
    main()
