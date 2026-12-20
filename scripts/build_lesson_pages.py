#!/usr/bin/env python3
"""Build static, crawlable lesson pages with YouTube embed + VideoObject JSON-LD,
plus sitemap.xml and video-sitemap.xml. Run after video_map.json changes.

Usage: python3 scripts/build_lesson_pages.py
Reads quizzes/video_map.json and quizzes/YYYY-MM-DD.json.
Writes lessons/YYYY-MM-DD.html, lessons/index.html, sitemap.xml, video-sitemap.xml, robots.txt.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://mrjkorea.github.io/daily-news-quiz"
SUB = "https://www.youtube.com/@mrjenglishnews?sub_confirmation=1"


def iso_duration(sec):
    sec = int(sec or 0)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    out = "PT"
    if h: out += f"{h}H"
    if m: out += f"{m}M"
    if s or out == "PT": out += f"{s}S"
    return out


def load_quiz(day):
    p = ROOT / "quizzes" / f"{day}.json"
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text())
    except Exception:
        return None


def esc(x):
    return html.escape(str(x or ""), quote=True)


def build():
    vmap_path = ROOT / "quizzes/video_map.json"
    vmap = json.loads(vmap_path.read_text()) if vmap_path.is_file() else {}
    tlinks_path = ROOT / "teachers/links.json"
    tlinks = json.loads(tlinks_path.read_text()) if tlinks_path.is_file() else {}
    lessons = ROOT / "lessons"
    lessons.mkdir(exist_ok=True)
    made = []
    video_urls = []
    for day in sorted(vmap, reverse=True):
        rec = vmap[day]
        vid = str(rec.get("video_id") or "")
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
            continue
        quiz = load_quiz(day) or {}
        title = rec.get("title") or quiz.get("headline") or f"Easy English News - {day}"
        headline = quiz.get("headline") or title
        desc = rec.get("description") or headline
        desc = re.sub(r"\s+", " ", desc).strip()
        if len(desc) > 450:
            desc = desc[:447].rsplit(" ", 1)[0] + "..."
        upload = rec.get("uploadDate") or day
        dur_sec = int(rec.get("duration") or 0)
        dur = iso_duration(dur_sec) if dur_sec else "PT6M"
        thumb = rec.get("thumbnailUrl") or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
        qs = quiz.get("questions") or []
        teacher_url = tlinks.get(day) or "https://drive.google.com/drive/folders/1L4XVljflg1q7ZqMiNz0nmS_GBYE1hhXM"
        qhtml = ""
        if qs:
            items = []
            for i, q in enumerate(qs, 1):
                ch = "".join(f"<li>{esc(c)}</li>" for c in (q.get("choices") or []))
                items.append(f'<li class="q"><p><b>{i}.</b> {esc(q.get("prompt"))}</p><ol type="A">{ch}</ol></li>')
            qhtml = ('<section class="quiz-preview"><h2>Free 6-question audio quiz</h2>'
                     '<ol class="qlist">' + "".join(items) + '</ol>'
                     f'<p><a class="cta" href="../quiz.html?id={esc(day)}">Take the interactive audio quiz</a></p></section>')
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{esc(title)} · Easy English News</title>
<meta name="description" content="{esc(desc)}"/>
<link rel="canonical" href="{SITE}/lessons/{esc(day)}.html"/>
<meta property="og:type" content="video.other"/>
<meta property="og:title" content="{esc(title)}"/>
<meta property="og:description" content="{esc(desc)}"/>
<meta property="og:image" content="{esc(thumb)}"/>
<meta property="og:video" content="https://www.youtube.com/embed/{vid}"/>
<script type="application/ld+json">
{json.dumps({
  "@context": "https://schema.org",
  "@type": "VideoObject",
  "name": title,
  "description": desc,
  "thumbnailUrl": [thumb],
  "uploadDate": upload if "T" in upload else upload + "T00:00:00+09:00",
  "duration": dur,
  "embedUrl": f"https://www.youtube.com/embed/{vid}",
  "contentUrl": f"https://www.youtube.com/watch?v={vid}",
  "publisher": {"@type": "Organization", "name": "Easy English News - Mr. Jay",
                "url": "https://www.youtube.com/@mrjenglishnews"}
}, ensure_ascii=False)}
</script>
<style>
body{{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#0c0a1d;color:#f5f4ff;line-height:1.55}}
main{{max-width:880px;margin:0 auto;padding:22px 16px 60px}}
a{{color:#ffd24a}} .top{{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center;margin-bottom:14px}}
.cta,.sub{{display:inline-block;padding:10px 16px;border-radius:999px;font-weight:800;text-decoration:none}}
.sub{{background:#ff0033;color:#fff}} .cta{{background:#ffd24a;color:#1b1030}} .teach{{color:#7ff0d2;font-weight:800;text-decoration:none}}
h1{{font-size:clamp(1.5rem,4vw,2.2rem);line-height:1.2;margin:.4rem 0 1rem}}
.frame{{position:relative;aspect-ratio:16/9;background:#000;border-radius:16px;overflow:hidden;margin:0 0 14px}}
.frame iframe{{position:absolute;inset:0;width:100%;height:100%;border:0}}
.meta{{color:#c9c4ea;font-size:.95rem}} .qlist{{padding-left:1.3rem}} .q{{margin:14px 0 22px}}
.quiz-preview{{background:#171436;border:1px solid #322c66;border-radius:18px;padding:16px 18px 20px;margin-top:26px}}
ol[type=A]{{columns:2;column-gap:28px;margin:.4rem 0 0}} @media(max-width:560px){{ol[type=A]{{columns:1}}}}
.quiz-preview .cta{{margin-top:8px}} .backlink{{color:#ffd24a;text-decoration:none;font-weight:800}}
footer{{margin-top:34px;color:#a7a1cc;font-size:.85rem}}
</style>
</head>
<body>
<main>
<div class="top">
  <a class="backlink" href="../index.html">← All Daily ESL News quizzes</a>
  <a class="teach" href="{esc(teacher_url)}" target="_blank" rel="noopener">Free Teacher Sheet (PDF)</a>
  <a class="sub" href="{SUB}" target="_blank" rel="noopener">▶ Subscribe on YouTube</a>
</div>
<p class="kicker">Daily ESL News · {esc(day)} · Easy English B1</p>
<h1>{esc(headline)}</h1>
<div class="frame"><iframe src="https://www.youtube.com/embed/{vid}?rel=0" title="{esc(title)}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>
<p class="meta">Step 1: Watch the lesson in clear, slow English. Step 2: Take the free 6-question audio quiz. Step 3: Practice the words.</p>
<p>
  <a class="cta" href="../quiz.html?id={esc(day)}">Open the interactive quiz</a>
  <a class="backlink" style="margin-left:12px" href="https://mrjkorea.github.io/news-words/index.html?date={esc(day)}" target="_blank" rel="noopener">Free flashcards &amp; words</a>
</p>
{qhtml}
<footer>Easy English News - Mr. Jay · 25+ years ESL teaching experience in Korea · Free for learners and ESL classrooms.</footer>
</main>
</body>
</html>
"""
        (lessons / f"{day}.html").write_text(page)
        made.append(day)
        video_urls.append((day, vid, title, desc, thumb, dur_sec or 360, upload))
    # lessons index
    rows = "".join(
        f'<li><a href="{esc(d)}.html">{esc((vmap[d].get("title") or d))}</a> <span>({esc(d)})</span></li>'
        for d in made
    )
    (lessons / "index.html").write_text(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Daily ESL News — Slow English Lessons &amp; Quizzes</title>
<meta name="description" content="Free clear, slow A2-B1 English listening lessons from Easy English News - Mr. Jay, with interactive audio quizzes and word practice."/>
<link rel="canonical" href="{SITE}/lessons/index.html"/>
<style>body{{font-family:system-ui,sans-serif;background:#0c0a1d;color:#f5f4ff;line-height:1.6;max-width:880px;margin:0 auto;padding:24px 16px}}a{{color:#ffd24a}}li{{margin:8px 0}}</style></head>
<body><h1>Daily ESL News — Slow English Lessons</h1>
<p>Free B1 English listening lessons with real news stories, captions, an interactive 6-question audio quiz, and word practice. Written for A2-B1 learners and ESL classrooms by Mr. Jay.</p>
<p><a href="../index.html">All interactive quizzes</a> · <a href="teachers/index.html">Free Teacher Classroom Kit</a> · <a href="{SUB}" target="_blank" rel="noopener">Subscribe on YouTube</a></p>
<ul>{rows}</ul></body></html>""")
    # sitemaps
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
             f'  <url><loc>{SITE}/</loc><priority>1.0</priority></url>',
             f'  <url><loc>{SITE}/quiz.html</loc><priority>0.8</priority></url>',
             f'  <url><loc>{SITE}/lessons/index.html</loc><priority>0.9</priority></url>',
             f'  <url><loc>{SITE}/teachers/index.html</loc><priority>0.9</priority></url>',
             f'  <url><loc>{SITE}/teachers/weekly.html</loc><priority>0.6</priority></url>']
    for day in made:
        lines.append(f'  <url><loc>{SITE}/lessons/{esc(day)}.html</loc><priority>0.8</priority></url>')
    lines.append('</urlset>')
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n")
    vlines = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">']
    for day, vid, title, desc, thumb, sec, upload in video_urls:
        pub = upload if "T" in upload else upload + "T00:00:00+09:00"
        vlines += [f'  <url><loc>{SITE}/lessons/{esc(day)}.html</loc><video:video>',
                   f'    <video:thumbnail_loc>{esc(thumb)}</video:thumbnail_loc>',
                   f'    <video:title>{esc(title)}</video:title>',
                   f'    <video:description>{esc(desc[:2048])}</video:description>',
                   f'    <video:player_loc>https://www.youtube.com/embed/{vid}</video:player_loc>',
                   f'    <video:duration>{int(sec)}</video:duration>',
                   f'    <video:publication_date>{esc(pub)}</video:publication_date>',
                   '    <video:family_friendly>yes</video:family_friendly>',
                   '  </video:video></url>']
    vlines.append('</urlset>')
    (ROOT / "video-sitemap.xml").write_text("\n".join(vlines) + "\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\nSitemap: {SITE}/video-sitemap.xml\n")
    print(json.dumps({"lesson_pages": len(made), "latest": made[0] if made else None}))


if __name__ == "__main__":
    build()
