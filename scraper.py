"""
============================================================
University RAG Chatbot — Phase 2: Web Scraper
============================================================
Scrapes text content from university website pages.
Usage:
    python scraper.py
============================================================
"""

import requests
from bs4 import BeautifulSoup
import os
import json
from tqdm import tqdm

# ─────────────────────────────────────────────
# 🔧 CONFIGURATION — Edit these URLs
# ─────────────────────────────────────────────
UNIVERSITY_URLS = [
    # Replace these with your actual university URLs
    "https://ul.edu.pk/page/Admission-Schedule",
    "https://ul.edu.pk/page/Fee-Structure",
    # "https://www.university.edu.pk/courses",
    "https://ul.edu.pk/academic-calendar",
    "https://ul.edu.pk/page/faculty-hostel",
    "https://ul.edu.pk/faculty-detail/MTIwNA==/faculty-of-computing-engineering",
    "https://ul.edu.pk/contact"
]

OUTPUT_DIR = "scraped_data"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "scraped_pages.json")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# ─────────────────────────────────────────────
# 📄 Scrape a single page
# ─────────────────────────────────────────────
def scrape_page(url: str) -> dict | None:
    """
    Fetches a URL and extracts clean text.
    Returns a dict with url, title, and text — or None on failure.
    """
    try:
        res = requests.get(url, timeout=10, headers=HEADERS)
        res.raise_for_status()

        soup = BeautifulSoup(res.text, "html.parser")

        # Remove noisy tags
        for tag in soup(["nav", "footer", "script", "style", "header",
                          "aside", "form", "noscript", "iframe"]):
            tag.decompose()

        # Page title
        title = soup.title.string.strip() if soup.title else url

        # Clean text
        text = soup.get_text(separator="\n", strip=True)

        # Remove blank lines
        lines = [line for line in text.splitlines() if line.strip()]
        clean_text = "\n".join(lines)

        return {
            "url": url,
            "title": title,
            "text": clean_text,
            "source": f"web:{url}"
        }

    except requests.exceptions.ConnectionError:
        print(f"  ⚠️  Could not connect to {url} — skipping (add real URLs in UNIVERSITY_URLS)")
        return None
    except requests.exceptions.Timeout:
        print(f"  ⚠️  Timeout for {url} — skipping")
        return None
    except Exception as e:
        print(f"  ❌ Error scraping {url}: {e}")
        return None


# ─────────────────────────────────────────────
# 🚀 Main Runner
# ─────────────────────────────────────────────
def main():
    print("\n🌐 University RAG Chatbot — Web Scraper")
    print("=" * 50)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    results = []

    for url in tqdm(UNIVERSITY_URLS, desc="Scraping pages"):
        data = scrape_page(url)
        if data:
            results.append(data)
            print(f"  ✅ Scraped: {data['title'][:60]}")

    # Save to JSON
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 50)
    print(f"✅ Scraped {len(results)}/{len(UNIVERSITY_URLS)} pages")
    print(f"📁 Saved to: {OUTPUT_FILE}")
    print("=" * 50)
    print("\n➡️  Next: Run python pdf_processor.py")


if __name__ == "__main__":
    main()
