"""
============================================================
University RAG Chatbot — Phase 2: PDF Processor
============================================================
Extracts and cleans text from all PDFs in the pdfs/ folder.
Usage:
    python pdf_processor.py
============================================================
"""

import pdfplumber
import os
import json
import re
from tqdm import tqdm

# ─────────────────────────────────────────────
# 🔧 CONFIGURATION
# ─────────────────────────────────────────────
PDF_DIR    = "pdfs"
OUTPUT_DIR = "scraped_data"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "pdf_pages.json")


# ─────────────────────────────────────────────
# 🧹 Text Cleaner
# ─────────────────────────────────────────────
def clean_text(text: str) -> str:
    """Remove extra whitespace, page artifacts, and blank lines."""
    if not text:
        return ""
    # Collapse multiple spaces
    text = re.sub(r" {2,}", " ", text)
    # Collapse multiple newlines
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Remove lines that are only numbers (page numbers)
    lines = [l for l in text.splitlines() if not re.fullmatch(r"\s*\d+\s*", l)]
    return "\n".join(lines).strip()


# ─────────────────────────────────────────────
# 📄 Extract text from one PDF
# ─────────────────────────────────────────────
def extract_pdf(filepath: str) -> list[dict]:
    """
    Extracts text page-by-page from a PDF.
    Returns a list of dicts — one per page.
    """
    filename = os.path.basename(filepath)
    pages = []

    try:
        with pdfplumber.open(filepath) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                raw = page.extract_text()
                text = clean_text(raw)
                if text:
                    pages.append({
                        "source": filename,
                        "page": i,
                        "text": text,
                        "total_pages": len(pdf.pages)
                    })
    except Exception as e:
        print(f"  ❌ Error reading {filename}: {e}")

    return pages


# ─────────────────────────────────────────────
# 🚀 Main Runner
# ─────────────────────────────────────────────
def main():
    print("\n📄 University RAG Chatbot — PDF Processor")
    print("=" * 50)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Find all PDFs
    pdf_files = [f for f in os.listdir(PDF_DIR) if f.lower().endswith(".pdf")]

    if not pdf_files:
        print(f"\n⚠️  No PDFs found in '{PDF_DIR}/' folder.")
        print("   Add university PDFs (admission policy, fee structure, etc.) and re-run.")
        return

    print(f"Found {len(pdf_files)} PDF(s) in '{PDF_DIR}/':\n")

    all_pages = []

    for filename in tqdm(pdf_files, desc="Processing PDFs"):
        filepath = os.path.join(PDF_DIR, filename)
        pages = extract_pdf(filepath)
        all_pages.extend(pages)
        print(f"  ✅ {filename} — {len(pages)} pages extracted")

    # Save to JSON
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_pages, f, ensure_ascii=False, indent=2)

    # Summary
    print("\n" + "=" * 50)
    print(f"✅ Total pages extracted : {len(all_pages)}")
    print(f"📁 Saved to              : {OUTPUT_FILE}")
    print("=" * 50)

    # Preview first page
    if all_pages:
        print("\n📋 Preview (first page):")
        print("-" * 40)
        print(f"  Source : {all_pages[0]['source']}")
        print(f"  Page   : {all_pages[0]['page']}")
        print(f"  Text   : {all_pages[0]['text'][:200]}...")
        print("-" * 40)

    print("\n➡️  Next: Run python verify_data.py to check both data sources")


if __name__ == "__main__":
    main()
