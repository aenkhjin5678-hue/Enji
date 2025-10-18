# save_top5_csv.py
import csv
import re
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

URL = "https://mse.mn/mn/news/"
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/124.0.0.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "mn-MN,mn;q=0.9,en-US;q=0.8,en;q=0.7",
    "Connection": "close",
}
NEWS_HREF_PAT = re.compile(r"/(mn/)?news", re.I)

def fetch_html(url: str) -> str:
    r = requests.get(url, headers=HEADERS, timeout=20, allow_redirects=True)
    r.raise_for_status()
    return r.text

def normalize_space(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip())

def extract_headlines(html: str, base_url: str):
    soup = BeautifulSoup(html, "lxml")
    candidates, seen = [], set()

    selectors = [
        "article a",
        "h2 a, h3 a",
        ".card a, .news a",
        "a"
    ]
    for sel in selectors:
        for a in soup.select(sel):
            href = a.get("href") or ""
            text = normalize_space(a.get_text(" ", strip=True))
            if not href or not text:
                continue
            href = urljoin(base_url, href)
            if len(text) < 8:
                continue
            key = (text, href)
            if key in seen:
                continue
            seen.add(key)
            candidates.append({"title": text, "link": href})

    # Drop nav/common junk
    drop_words = ("бидний тухай", "хайх", "нүүр", "холбоо барих", "privacy", "terms")
    cleaned = []
    for it in candidates:
        low = it["title"].lower()
        if any(w in low for w in drop_words):
            continue
        if any(it["link"].lower().endswith(ext) for ext in (".pdf", ".jpg", ".png", ".gif")):
            continue
        cleaned.append(it)

    # Deduplicate by title
    final, seen_title = [], set()
    for it in cleaned:
        if it["title"] in seen_title:
            continue
        seen_title.add(it["title"])
        final.append(it)
    return final

def save_csv(items, path="top5_news.csv"):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["title", "link", "collected_at"])
        for it in items:
            writer.writerow([it["title"], it["link"], ts])
    return path

def main():
    try:
        html = fetch_html(URL)
    except Exception as e:
        print("[АЛДАА] Хуудсыг уншиж чадсангүй:", e)
        return
    items = extract_headlines(html, URL)
    if not items:
        print("Мэдээ олдсонгүй (сайт JS-ээр ачаалж байж болно).")
        return

    top5 = items[:5]
    out = save_csv(top5, "top5_news.csv")
    print(f"[OK] {len(top5)} мэдээг CSV файлд хадгаллаа → {out}")

if __name__ == "__main__":
    main()
