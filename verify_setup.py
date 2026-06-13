"""
============================================================
University RAG Chatbot — Phase 1: Setup Verification Script
============================================================
Run this after completing setup to confirm everything works:
    python verify_setup.py
============================================================
"""

import sys
import os

PASS = "  ✅"
FAIL = "  ❌"
WARN = "  ⚠️ "

def check(label, fn):
    try:
        result = fn()
        print(f"{PASS} {label}{(' — ' + result) if result else ''}")
        return True
    except Exception as e:
        print(f"{FAIL} {label} — {e}")
        return False

print("\n🎓 University RAG Chatbot — Environment Check")
print("=" * 50)

results = []

# Python version
def check_python():
    v = sys.version_info
    assert v.major == 3 and v.minor >= 10, f"Python 3.10+ required, got {v.major}.{v.minor}"
    return f"Python {v.major}.{v.minor}.{v.micro}"
results.append(check("Python 3.10+", check_python))

# Core packages
packages = [
    ("pdfplumber",              "pdfplumber"),
    ("LangChain Text Splitters","langchain_text_splitters"),
    ("Sentence Transformers",   "sentence_transformers"),
    ("Pinecone",                "pinecone"),
    ("Google Generative AI",    "google.generativeai"),
    ("FastAPI",                 "fastapi"),
    ("Uvicorn",                 "uvicorn"),
    ("Python Dotenv",           "dotenv"),
    ("BeautifulSoup4",          "bs4"),
    ("Requests",                "requests"),
    ("tqdm",                    "tqdm"),
]

print("\n📦 Python Packages:")
for name, module in packages:
    results.append(check(name, lambda m=module: __import__(m) and None))

# .env file
print("\n🔑 Environment Variables:")
def check_env_file():
    assert os.path.exists(".env"), ".env file not found — copy .env.example to .env"
    return "Found"
results.append(check(".env file exists", check_env_file))

def check_pinecone_key():
    from dotenv import load_dotenv
    load_dotenv()
    key = os.getenv("APP_PINECONE_API_KEY", "")
    assert key and key != "pcsk_5HhxhJ_4AANg9WToZyzXkxqxjtTTMEYoQkiou52ougQLJ7cWt5EwncrnCkZ4maS2UmJrsD", "APP_PINECONE_API_KEY not set in .env"
    return "Set ✓"
results.append(check("APP_PINECONE_API_KEY", check_pinecone_key))

def check_gemini_key():
    from dotenv import load_dotenv
    load_dotenv()
    key = os.getenv("APP_GEMINI_API_KEY", "")
    assert key and key != "AIzaSyB-5NPm2t0TOcYsSU1Hh2b1uKHmUqEPq_A", "APP_GEMINI_API_KEY not set in .env"
    return "Set ✓"
results.append(check("APP_GEMINI_API_KEY", check_gemini_key))

# pdfs folder
print("\n📁 Project Structure:")
def check_pdfs_folder():
    if not os.path.exists("pdfs"):
        os.makedirs("pdfs")
        return "Created pdfs/ folder"
    return "Exists"
results.append(check("pdfs/ folder", check_pdfs_folder))

# Summary
passed = sum(results)
total = len(results)
print("\n" + "=" * 50)
if passed == total:
    print(f"🎉 All {total} checks passed! You're ready for Phase 2.")
else:
    print(f"⚠️  {passed}/{total} checks passed. Fix the ❌ items above before proceeding.")
print("=" * 50 + "\n")
