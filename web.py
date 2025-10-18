# -*- coding: utf-8 -*-
"""
top5_news_excluding_ariljaa_with_content.csv → news.html
CSV багана: title, link, content, collected_at
Ашиглах:
    python3 csv_to_html.py
"""

import csv
from pathlib import Path
from datetime import datetime

INPUT_CSV = "top5_news_excluding_ariljaa_with_content.csv"
OUTPUT_HTML = "news.html"
PAGE_TITLE = "Арилжааны мэдээг хассан — Өнөөдрийн 5 мэдээ"

def html_escape(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def build_html(rows):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    # ——— Head + styles
    head = f"""<!doctype html>
<html lang="mn">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html_escape(PAGE_TITLE)}</title>
  <style>
    :root {{
      --bg:#0b0e13; --card:#121826; --text:#eef2ff; --muted:#94a3b8; --accent:#60a5fa; --border:#1f2937;
    }}
    * {{ box-sizing:border-box; }}
    body {{
      margin:0; font-family: system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;
      background:linear-gradient(180deg,#0b0e13 0%,#0f172a 100%); color:var(--text);
    }}
    .wrap {{ max-width:1100px; margin:40px auto; padding:0 20px; }}
    header h1 {{ margin:0 0 6px; font-size:28px; letter-spacing:.2px; }}
    header .sub {{ color:var(--muted); font-size:14px; }}
    .grid {{
      display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:18px; margin-top:22px;
    }}
    .card {{
      background:var(--card); border:1px solid var(--border); border-radius:16px; padding:18px;
      box-shadow:0 10px 26px rgba(0,0,0,.25);
      transition:transform .15s ease, box-shadow .15s ease, border-color .15s ease;
    }}
    .card:hover {{ transform:translateY(-2px); border-color:#334155; box-shadow:0 14px 30px rgba(0,0,0,.35); }}
    .title {{
      font-weight:700; font-size:17px; line-height:1.35; margin:0 0 10px;
    }}
    .title a {{ color:var(--text); text-decoration:none; }}
    .title a:hover {{ color:var(--accent); text-decoration:underline; }}
    .meta {{ color:var(--muted); font-size:12px; margin-bottom:10px; }}
    .content {{ font-size:14px; color:#dbeafe; line-height:1.55; white-space:pre-wrap; }}
    footer {{ margin:26px 0 10px; color:var(--muted); font-size:12px; text-align:center; }}
    .badge {{
      display:inline-block; padding:5px 10px; border-radius:999px; background:#0b1220; border:1px solid var(--border);
      color:#93c5fd; font-size:12px; margin-left:6px;
    }}
    .topbar {{
      display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap;
    }}
    .btn {{
      display:inline-flex; align-items:center; gap:6px; text-decoration:none; padding:8px 12px; border-radius:10px;
      background:#0b1220; border:1px solid var(--border); color:#c7d2fe; font-size:13px;
    }}
    .btn:hover {{ border-color:#334155; color:#93c5fd; }}
    .srch {{
      flex:1 1 260px; background:#0b1220; border:1px solid var(--border); color:#e2e8f0; padding:10px 12px;
      border-radius:10px; outline:none;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="topbar">
      <div>
        <h1>{html_escape(PAGE_TITLE)} <span class="badge">CSV → HTML</span></h1>
        <div class="sub">Сүүлд шинэчилсэн: {now}</div>
      </div>
      <div style="display:flex; gap:10px; align-items:center;">
        <input id="q" class="srch" type="search" placeholder="Хайлт (гарчиг/агуулга)…" oninput="filterCards()"/>
        <a class="btn" href="{html_escape(INPUT_CSV)}" download>CSV татах</a>
      </div>
    </header>
    <section id="grid" class="grid">
"""
    # ——— Cards
    cards = []
    for r in rows:
        title = html_escape(r.get("title",""))
        link = html_escape(r.get("link",""))
        content = html_escape(r.get("content","")).strip() or "(контент татагдсангүй)"
        collected = html_escape(r.get("collected_at",""))
        card = f"""
      <article class="card" data-search="{(title + ' ' + content).lower()}">
        <h2 class="title"><a href="{link}" target="_blank" rel="noopener noreferrer">{title}</a></h2>
        <div class="meta">Хураангуй / Контент • {collected}</div>
        <div class="content">{content}</div>
      </article>
"""
        cards.append(card)

    # ——— Footer + JS
    tail = """
    </section>
    <footer>Энэхүү хуудас нь CSV файлыг суурь болгож автоматаар үүссэн статик HTML танилцуулга юм.</footer>
  </div>
  <script>
    function filterCards(){
      const q = (document.getElementById('q').value || '').trim().toLowerCase();
      const cards = document.querySelectorAll('.card');
      cards.forEach(c => {
        const hay = c.getAttribute('data-search') || '';
        c.style.display = (!q || hay.includes(q)) ? '' : 'none';
      });
    }
  </script>
</body>
</html>"""
    return head + "".join(cards) + tail

def read_csv_rows(path: str):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"CSV олдсонгүй: {p.resolve()}")
    rows = []
    with p.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # багана нэр таарч байгаа эсэхийг баталгаажуулъя
            rows.append({
                "title": row.get("title","").strip(),
                "link": row.get("link","").strip(),
                "content": row.get("content","").strip(),
                "collected_at": row.get("collected_at","").strip(),
            })
    return rows

def main():
    rows = read_csv_rows(INPUT_CSV)
    html = build_html(rows)
    Path(OUTPUT_HTML).write_text(html, encoding="utf-8")
    print(f"[OK] HTML үүсгэлээ → {OUTPUT_HTML}")

if __name__ == "__main__":
    main()
