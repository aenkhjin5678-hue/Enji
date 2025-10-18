# save_top5_csv_with_content.py
import csv
import re
from datetime import datetime
from urllib.parse import urljoin, urlparse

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
            # link нь зураг/pdf биш
            if any(href.lower().endswith(ext) for ext in (".pdf", ".jpg", ".png", ".gif", ".jpeg", ".webp")):
                continue
            key = (text, href)
            if key in seen:
                continue
            seen.add(key)
            candidates.append({"title": text, "link": href})

    # хэрэггүй цэснүүдийг шүүх
    drop_words = ("бидний тухай", "хайх", "нүүр", "холбоо барих", "privacy", "terms")
    cleaned, seen_title = [], set()
    for it in candidates:
        low = it["title"].lower()
        if any(w in low for w in drop_words):
            continue
        if it["title"] in seen_title:
            continue
        seen_title.add(it["title"])
        cleaned.append(it)

    return cleaned

def extract_article_text(html: str) -> str:
    """
    Нийтлэлийн үндсэн агуулгыг (эхний 3–6 догол мөр) буцаана.
    MSE сайтын бүтэц өөрчлөгдвөл доорх selector-уудаас аль нэг нь таарна.
    """
    soup = BeautifulSoup(html, "lxml")

    # Боломжит контент хэсгүүд (эрэмбэлсэн туршилтын жагсаалт)
    candidates = [
        "article",                          # нийтлэг
        "div.post-content",                 # WordPress хэв шинж
        "div.entry-content",
        "div.article-content",
        "div.news-content",
        "div.content",
        "section.content",
        "main article",
    ]

    container = None
    for sel in candidates:
        container = soup.select_one(sel)
        if container and container.get_text(strip=True):
            break

    if not container:
        # Фаллбэк — бүх p-ийг документээс түүж үзэх (эрс хатуу биш)
        paragraphs = [normalize_space(p.get_text(" ", strip=True)) for p in soup.find_all("p")]
    else:
        paragraphs = [normalize_space(p.get_text(" ", strip=True)) for p in container.find_all("p")]

    # Хоосон, эсвэл богино текстүүдийг шүүх
    paragraphs = [p for p in paragraphs if len(p) >= 40]
    if not paragraphs:
        # Заримдаа <li> дээр богино өгүүлбэрүүд байдаг
        lis = [normalize_space(li.get_text(" ", strip=True)) for li in (container.find_all("li") if container else [])]
        lis = [x for x in lis if len(x) >= 40]
        paragraphs = lis

    # Эхний 3–6 догол мөрийг авна (хэт урт бол тайр)
    content = "\n\n".join(paragraphs[:6])
    return content[:3000]  # CSV-д хэт урт биш байлгахын тулд тайрлаа

def scrape_top5_with_content(list_url: str):
    try:
        html = fetch_html(list_url)
    except Exception as e:
        print("[АЛДАА] Жагсаалтын хуудсыг уншиж чадсангүй:", e)
        return []

    items = extract_headlines(html, list_url)
    top5 = items[:5]

    out = []
    for it in top5:
        link = it["link"]
        # гаднын домэйн руу үсрэх бол ч бас оролдож үзнэ
        try:
            article_html = fetch_html(link)
            content = extract_article_text(article_html)
        except Exception as e:
            print(f"[WARN] Контент татаж чадсангүй: {link} | {e}")
            content = ""

        out.append({
            "title": it["title"],
            "link": link,
            "content": content if content else "(контент татагдсангүй)",
        })
    return out

def save_csv(rows: list, path="top5_news_with_content.csv"):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["title", "link", "content", "collected_at"])
        for r in rows:
            writer.writerow([r["title"], r["link"], r["content"], ts])
    return path

def main():
    rows = scrape_top5_with_content(URL)
    if not rows:
        print("Мэдээ олдсонгүй эсвэл контент татагдсангүй (сайт JS-аар ачаалдаг байж болно).")
        return
    out = save_csv(rows, "top5_news_with_content.csv")
    print(f"[OK] {len(rows)} мэдээг CSV файлд хадгаллаа → {out}")

if __name__ == "__main__":
    main()
