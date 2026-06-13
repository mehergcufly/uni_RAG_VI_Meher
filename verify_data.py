"""
============================================================
University RAG Chatbot — Phase 2: Data Verification
============================================================
Run after scraper.py and pdf_processor.py to confirm
both data sources are ready for Phase 3 (RAG pipeline).
Usage:
    python verify_data.py
============================================================
"""

import os
import json

PASS = "  ✅"
FAIL = "  ❌"
WARN = "  ⚠️ "

PDF_OUTPUT   = os.path.join("scraped_data", "pdf_pages.json")
WEB_OUTPUT   = os.path.join("scraped_data", "scraped_pages.json")

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def check(label, fn):
    try:
        result = fn()
        print(f"{PASS} {label}{(' — ' + str(result)) if result else ''}")
        return True
    except Exception as e:
        print(f"{FAIL} {label} — {e}")
        return False

print("\n🔍 University RAG Chatbot — Data Verification")
print("=" * 50)

results = []

# Check scraped_data folder
print("\n📁 Output Folder:")
results.append(check("scraped_data/ exists", lambda: os.path.isdir("scraped_data") or (_ for _ in ()).throw(Exception("Not found"))))

# Check PDF data
print("\n📄 PDF Data:")
def check_pdf_file():
    assert os.path.exists(PDF_OUTPUT), f"{PDF_OUTPUT} not found — run pdf_processor.py first"
    return "Found"
results.append(check("pdf_pages.json exists", check_pdf_file))

def check_pdf_content():
    data = load_json(PDF_OUTPUT)
    assert len(data) > 0, "No pages extracted — add PDFs to pdfs/ folder"
    return f"{len(data)} pages"
results.append(check("PDF pages extracted", check_pdf_content))

def check_pdf_fields():
    data = load_json(PDF_OUTPUT)
    required = {"source", "page", "text"}
    for item in data[:3]:
        missing = required - set(item.keys())
        assert not missing, f"Missing fields: {missing}"
    return "source, page, text ✓"
results.append(check("PDF data fields valid", check_pdf_fields))

def check_pdf_text_quality():
    data = load_json(PDF_OUTPUT)
    short = [d for d in data if len(d.get("text", "")) < 50]
    pct = len(short) / len(data) * 100
    assert pct < 50, f"{pct:.0f}% of pages have very short text — check your PDFs"
    return f"{len(data) - len(short)}/{len(data)} pages have good content"
results.append(check("PDF text quality", check_pdf_text_quality))

# Check web data
print("\n🌐 Web Scraped Data:")
def check_web_file():
    assert os.path.exists(WEB_OUTPUT), f"{WEB_OUTPUT} not found — run scraper.py first"
    return "Found"
results.append(check("scraped_pages.json exists", check_web_file))

def check_web_content():
    data = load_json(WEB_OUTPUT)
    # Web data may be empty if URLs weren't configured yet
    if len(data) == 0:
        raise Exception("0 pages — update UNIVERSITY_URLS in scraper.py and re-run")
    return f"{len(data)} pages"
results.append(check("Web pages scraped", check_web_content))

# Combined stats
print("\n📊 Combined Dataset:")
def check_combined():
    pdf_data = load_json(PDF_OUTPUT) if os.path.exists(PDF_OUTPUT) else []
    web_data = load_json(WEB_OUTPUT) if os.path.exists(WEB_OUTPUT) else []
    total = len(pdf_data) + len(web_data)
    assert total > 0, "No data found at all"
    total_chars = sum(len(d.get("text","")) for d in pdf_data + web_data)
    return f"{total} total items, ~{total_chars:,} characters"
results.append(check("Total data collected", check_combined))

# Summary
passed = sum(results)
total  = len(results)
print("\n" + "=" * 50)
if passed == total:
    print(f"🎉 All {total} checks passed! Ready for Phase 3 — RAG Pipeline.")
else:
    print(f"⚠️  {passed}/{total} checks passed. Fix the ❌ items above.")
print("=" * 50 + "\n")
