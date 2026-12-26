#!/usr/bin/env python3
"""Regenerate feed.xml (podcast RSS) and index.html from episodes.json.

Future episode: append one entry to episodes.json, upload its MP3 to the
Internet Archive item named in ia_item_id as ia_filename, drop its thumbnail
in assets/, then run:  python3 generate_feed.py
"""
import html
import json
from datetime import datetime
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

# ---- Config: change these if the site moves (e.g. custom domain) ----
BASE_URL = "https://kareem19.github.io/anaesthesia-pearls-podcast/"
SHOW_TITLE = "Anaesthesia Pearls | جرعة تخدير"
SHOW_DESCRIPTION = (
    "Clinical anaesthesia pearls explained in Egyptian Arabic dialect, "
    "with medical terms, drug names and doses in English. For anaesthetists."
)
SHOW_AUTHOR = "Kareem Salem"
SHOW_LANGUAGE = "ar-eg"
COVER_PATH = "assets/cover.jpg"
HEADER_PATH = "assets/header.jpg"
# -----------------------------------------------------------------------

HERE = Path(__file__).parent


def ia_url(ep):
    return f"https://archive.org/download/{ep['ia_item_id']}/{ep['ia_filename']}"


def duration_hms(secs):
    secs = int(secs)
    return f"{secs // 3600:02d}:{secs % 3600 // 60:02d}:{secs % 60:02d}"


def rfc822(iso):
    return format_datetime(datetime.fromisoformat(iso))


def build_feed(episodes):
    # Newest first, as podcast apps expect.
    eps = sorted(episodes, key=lambda e: e["pub_date"], reverse=True)
    cover = BASE_URL + COVER_PATH
    items = []
    for ep in eps:
        topics = "".join(f"<li>{escape(t)}</li>" for t in ep.get("topics", []))
        desc_html = f"<p>{escape(ep['description'])}</p>" + (
            f"<ul>{topics}</ul>" if topics else ""
        )
        items.append(f"""    <item>
      <title>{escape(ep['title'])}</title>
      <description>{escape(ep['description'])}</description>
      <content:encoded><![CDATA[{desc_html}]]></content:encoded>
      <pubDate>{rfc822(ep['pub_date'])}</pubDate>
      <enclosure url="{ia_url(ep)}" length="{ep['file_size_bytes']}" type="audio/mpeg"/>
      <guid isPermaLink="false">{BASE_URL}episodes/{ep['slug_short']}</guid>
      <itunes:episode>{ep['number']}</itunes:episode>
      <itunes:duration>{duration_hms(ep['duration_secs'])}</itunes:duration>
      <itunes:explicit>false</itunes:explicit>
      <itunes:image href="{BASE_URL}{ep['thumbnail']}"/>
    </item>""")
    last_build = rfc822(max(e["pub_date"] for e in episodes))
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"
     xmlns:content="http://purl.org/rss/1.0/modules/content/"
     xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{escape(SHOW_TITLE)}</title>
    <link>{BASE_URL}</link>
    <atom:link href="{BASE_URL}feed.xml" rel="self" type="application/rss+xml"/>
    <description>{escape(SHOW_DESCRIPTION)}</description>
    <language>{SHOW_LANGUAGE}</language>
    <lastBuildDate>{last_build}</lastBuildDate>
    <itunes:author>{escape(SHOW_AUTHOR)}</itunes:author>
    <itunes:owner>
      <itunes:name>{escape(SHOW_AUTHOR)}</itunes:name>
    </itunes:owner>
    <itunes:type>episodic</itunes:type>
    <itunes:explicit>false</itunes:explicit>
    <itunes:image href="{cover}"/>
    <image>
      <url>{cover}</url>
      <title>{escape(SHOW_TITLE)}</title>
      <link>{BASE_URL}</link>
    </image>
    <itunes:category text="Health &amp; Fitness">
      <itunes:category text="Medicine"/>
    </itunes:category>
{chr(10).join(items)}
  </channel>
</rss>
"""


def build_index(episodes):
    eps = sorted(episodes, key=lambda e: e["number"])
    cards = []
    for ep in eps:
        date = datetime.fromisoformat(ep["pub_date"]).strftime("%d %b %Y")
        topics = "".join(f"<li>{html.escape(t)}</li>" for t in ep.get("topics", []))
        cards.append(f"""    <article class="episode">
      <img src="{ep['thumbnail']}" alt="{html.escape(ep['title'])}" loading="lazy">
      <div>
        <h2>EP {ep['number']:02d} · {html.escape(ep['title'].replace('Anaesthesia Pearls: ', ''))}</h2>
        <p class="meta">{date} · {duration_hms(ep['duration_secs'])}</p>
        <p dir="auto">{html.escape(ep['description'])}</p>
        <ul>{topics}</ul>
        <audio controls preload="none" src="{ia_url(ep)}"></audio>
      </div>
    </article>""")
    return f"""<!DOCTYPE html>
<html lang="ar" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(SHOW_TITLE)}</title>
<meta name="description" content="{html.escape(SHOW_DESCRIPTION)}">
<link rel="alternate" type="application/rss+xml" title="{html.escape(SHOW_TITLE)}" href="feed.xml">
<style>
  :root {{ --navy:#0a1e3f; --navy2:#10294f; --coral:#ff6b5a; --gold:#ffd166; --ink:#f4f6fb; --muted:#b9c4d8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; background:var(--navy); color:var(--ink); }}
  header img {{ width:100%; display:block; }}
  main {{ max-width:900px; margin:0 auto; padding:24px 16px 64px; }}
  .subscribe {{ display:flex; gap:12px; flex-wrap:wrap; align-items:center; margin:8px 0 28px; }}
  .subscribe a {{ background:var(--coral); color:#fff; padding:10px 18px; border-radius:999px; text-decoration:none; font-weight:700; }}
  .subscribe code {{ background:var(--navy2); color:var(--gold); padding:10px 14px; border-radius:8px; word-break:break-all; }}
  .episode {{ display:flex; gap:18px; background:var(--navy2); border:1px solid #1d3a66; border-radius:16px; padding:18px; margin-bottom:18px; }}
  .episode img {{ width:150px; height:150px; border-radius:12px; object-fit:cover; flex:none; }}
  .episode h2 {{ margin:0 0 6px; font-size:1.15rem; color:var(--gold); }}
  .meta {{ color:var(--muted); margin:0 0 8px; font-size:.9rem; }}
  .episode ul {{ margin:8px 0 14px; padding-left:20px; color:var(--muted); }}
  audio {{ width:100%; }}
  footer {{ text-align:center; color:var(--muted); padding:24px; font-size:.9rem; }}
  @media (max-width:600px) {{ .episode {{ flex-direction:column; }} .episode img {{ width:100%; height:auto; }} }}
</style>
</head>
<body>
<header><img src="{HEADER_PATH}" alt="{html.escape(SHOW_TITLE)}"></header>
<main>
  <p dir="auto">{html.escape(SHOW_DESCRIPTION)}</p>
  <div class="subscribe">
    <a href="feed.xml">RSS Feed</a>
    <code>{BASE_URL}feed.xml</code>
  </div>
{chr(10).join(cards)}
</main>
<footer>{html.escape(SHOW_TITLE)} · {html.escape(SHOW_AUTHOR)}</footer>
</body>
</html>
"""


def main():
    data = json.loads((HERE / "episodes.json").read_text(encoding="utf-8"))
    episodes = data["episodes"]
    (HERE / "feed.xml").write_text(build_feed(episodes), encoding="utf-8")
    (HERE / "index.html").write_text(build_index(episodes), encoding="utf-8")
    print(f"Wrote feed.xml + index.html with {len(episodes)} episodes")
    print(f"Feed URL: {BASE_URL}feed.xml")


if __name__ == "__main__":
    main()
