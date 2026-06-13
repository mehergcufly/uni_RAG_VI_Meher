"""
============================================================
University RAG Chatbot — Phase 3: RAG Pipeline
============================================================
Loads PDF + web data → chunks text → creates embeddings
→ upserts into Pinecone vector database.

Usage:
    python rag_pinecone.py
============================================================
"""

import os
import json
import time
from tqdm import tqdm
from dotenv import load_dotenv

from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone, ServerlessSpec

load_dotenv()

# ─────────────────────────────────────────────
# 🔧 CONFIGURATION
# ─────────────────────────────────────────────
PINECONE_API_KEY   = os.getenv("APP_PINECONE_API_KEY")
PINECONE_INDEX     = os.getenv("APP_PINECONE_INDEX", "uni-chatbot")

PDF_DATA_FILE      = os.path.join("scraped_data", "pdf_pages.json")
WEB_DATA_FILE      = os.path.join("scraped_data", "scraped_pages.json")

CHUNK_SIZE         = 800      # characters per chunk
CHUNK_OVERLAP      = 150      # overlap between chunks
BATCH_SIZE         = 100      # vectors per upsert batch

EMBEDDING_MODEL    = "all-MiniLM-L6-v2"   # 384 dimensions, free & local
EMBEDDING_DIM      = 384

PINECONE_CLOUD     = "aws"
PINECONE_REGION    = "us-east-1"          # free tier region


# ─────────────────────────────────────────────
# 📥 Load Data
# ─────────────────────────────────────────────
def load_data() -> list[dict]:
    """Load and merge PDF pages and web scraped pages."""
    all_data = []

    # PDF data
    if os.path.exists(PDF_DATA_FILE):
        with open(PDF_DATA_FILE, "r", encoding="utf-8") as f:
            pdf_pages = json.load(f)
        print(f"  📄 Loaded {len(pdf_pages)} PDF pages")
        all_data.extend(pdf_pages)
    else:
        print(f"  ⚠️  {PDF_DATA_FILE} not found — run pdf_processor.py first")

    # Web data
    if os.path.exists(WEB_DATA_FILE):
        with open(WEB_DATA_FILE, "r", encoding="utf-8") as f:
            web_pages = json.load(f)
        print(f"  🌐 Loaded {len(web_pages)} web pages")
        all_data.extend(web_pages)
    else:
        print(f"  ⚠️  {WEB_DATA_FILE} not found — scraper.py not yet run (OK to skip)")

    return all_data


# ─────────────────────────────────────────────
# ✂️  Chunker
# ─────────────────────────────────────────────
def chunk_documents(documents: list[dict]) -> list[dict]:
    """
    Splits each document's text into overlapping chunks.
    Preserves source metadata for retrieval attribution.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []
    for doc in documents:
        text   = doc.get("text", "").strip()
        source = doc.get("source", "unknown")
        page   = doc.get("page", 0)

        if not text:
            continue

        splits = splitter.split_text(text)

        for i, chunk_text in enumerate(splits):
            chunks.append({
                "id":     f"{source}_p{page}_c{i}",
                "text":   chunk_text,
                "source": source,
                "page":   page,
                "chunk":  i
            })

    return chunks


# ─────────────────────────────────────────────
# 🔢 Embedder
# ─────────────────────────────────────────────
def embed_chunks(chunks: list[dict], model: SentenceTransformer) -> list[dict]:
    """
    Generates 384-dim embeddings for every chunk.
    Adds 'vector' field to each chunk dict.
    """
    texts   = [c["text"] for c in chunks]
    vectors = model.encode(texts, show_progress_bar=True, batch_size=32)

    for chunk, vec in zip(chunks, vectors):
        chunk["vector"] = vec.tolist()

    return chunks


# ─────────────────────────────────────────────
# ☁️  Pinecone Setup
# ─────────────────────────────────────────────
def setup_pinecone() -> object:
    """
    Connects to Pinecone and creates the index if it doesn't exist.
    Returns the index object.
    """
    pc = Pinecone(api_key=PINECONE_API_KEY)

    existing = [idx.name for idx in pc.list_indexes()]

    if PINECONE_INDEX not in existing:
        print(f"  🆕 Creating Pinecone index '{PINECONE_INDEX}'...")
        pc.create_index(
            name      = PINECONE_INDEX,
            dimension = EMBEDDING_DIM,
            metric    = "cosine",
            spec      = ServerlessSpec(cloud=PINECONE_CLOUD, region=PINECONE_REGION)
        )
        # Wait for index to be ready
        print("  ⏳ Waiting for index to initialise...")
        while not pc.describe_index(PINECONE_INDEX).status["ready"]:
            time.sleep(2)
        print("  ✅ Index ready!")
    else:
        print(f"  ✅ Index '{PINECONE_INDEX}' already exists")

    return pc.Index(PINECONE_INDEX)


# ─────────────────────────────────────────────
# 📤 Upserter
# ─────────────────────────────────────────────
def upsert_to_pinecone(index, chunks: list[dict]):
    """
    Uploads vectors + metadata to Pinecone in batches.
    """
    total   = len(chunks)
    batches = [chunks[i:i + BATCH_SIZE] for i in range(0, total, BATCH_SIZE)]

    for batch in tqdm(batches, desc="Uploading to Pinecone"):
        vectors = [
            {
                "id":       c["id"],
                "values":   c["vector"],
                "metadata": {
                    "text":   c["text"],
                    "source": c["source"],
                    "page":   c["page"],
                    "chunk":  c["chunk"]
                }
            }
            for c in batch
        ]
        index.upsert(vectors=vectors)


# ─────────────────────────────────────────────
# 🧪 Test Query
# ─────────────────────────────────────────────
def test_query(index, model: SentenceTransformer):
    """Runs a quick retrieval test to verify the pipeline works."""
    query      = "What are the admission requirements?"
    query_vec  = model.encode([query]).tolist()[0]

    results = index.query(vector=query_vec, top_k=3, include_metadata=True)

    print("\n🧪 Test Query: 'What are the admission requirements?'")
    print("-" * 50)

    if not results.matches:
        print("  ⚠️  No results — index may still be syncing, try again in 30s")
        return

    for i, match in enumerate(results.matches, 1):
        print(f"\n  Result {i} (score: {match.score:.3f})")
        print(f"  Source : {match.metadata.get('source', 'N/A')}")
        print(f"  Page   : {match.metadata.get('page', 'N/A')}")
        print(f"  Text   : {match.metadata.get('text', '')[:150]}...")


# ─────────────────────────────────────────────
# 🚀 Main Runner
# ─────────────────────────────────────────────
def main():
    print("\n🚀 University RAG Chatbot — RAG Pipeline")
    print("=" * 50)

    # Validate env
    if not PINECONE_API_KEY:
        print("❌ APP_PINECONE_API_KEY not set in .env — aborting")
        return

    # Step 1: Load data
    print("\n📥 Step 1: Loading data...")
    documents = load_data()
    if not documents:
        print("❌ No data found — run Phase 2 scripts first")
        return
    print(f"  📊 Total documents loaded: {len(documents)}")

    # Step 2: Chunk
    print("\n✂️  Step 2: Chunking documents...")
    chunks = chunk_documents(documents)
    print(f"  📊 Total chunks created: {len(chunks)}")
    avg = sum(len(c["text"]) for c in chunks) / len(chunks)
    print(f"  📏 Average chunk size  : {avg:.0f} characters")

    # Step 3: Embed
    print(f"\n🔢 Step 3: Embedding with '{EMBEDDING_MODEL}'...")
    print("  ⏳ Loading model (first run downloads ~90MB)...")
    embed_model = SentenceTransformer(EMBEDDING_MODEL)
    chunks = embed_chunks(chunks, embed_model)
    print(f"  ✅ {len(chunks)} vectors created ({EMBEDDING_DIM} dimensions each)")

    # Step 4: Pinecone setup
    print(f"\n☁️  Step 4: Connecting to Pinecone...")
    index = setup_pinecone()

    # Step 5: Upsert
    print(f"\n📤 Step 5: Uploading vectors to Pinecone...")
    upsert_to_pinecone(index, chunks)

    # Step 6: Verify
    print("\n📊 Step 6: Verifying upload...")
    stats = index.describe_index_stats()
    print(f"  ✅ Vectors in index: {stats.total_vector_count}")

    # Step 7: Test query
    test_query(index, embed_model)

    print("\n" + "=" * 50)
    print("🎉 Upload complete! Pinecone index is ready.")
    print(f"   Index name : {PINECONE_INDEX}")
    print(f"   Vectors    : {stats.total_vector_count}")
    print("=" * 50)
    print("\n➡️  Next: Run the Phase 4 backend — uvicorn main:app --reload")


if __name__ == "__main__":
    main()
