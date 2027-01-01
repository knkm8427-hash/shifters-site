#!/usr/bin/env python3
"""쉬프터즈 홈페이지 빌드 스크립트.

src/ 의 페이지 + data/works.json + media/ 를 합쳐 dist/ 에 배포용 정적 사이트를 만듭니다.
검색 등록에 필요한 태그(네이버 소유확인, canonical, 공유 미리보기, 구조화 데이터)와
robots.txt, sitemap.xml 도 여기서 함께 만듭니다.

사용법:  python3 scripts/build.py
"""
from __future__ import annotations

import datetime as dt
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
DATA = ROOT / "data" / "works.json"
SITE = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
BASE = SITE["base_url"].rstrip("/")

# 페이지별 주소와 검색 결과에 보일 제목·설명
PAGES = {
    "index.html": "/",
    "works.html": "/works",
    "about.html": "/about",
    "contact.html": "/contact",
    "column.html": "/column",
}
COLUMNS_DIR = ROOT / "data" / "columns"
LIVE_COLUMNS: list = []


def load_columns(preview: bool = True) -> list:
    """data/columns/*.md (머리말 + 본문)를 읽어 최신순 목록으로 돌려줍니다."""
    import re
    items = []
    for f in sorted(COLUMNS_DIR.glob("*.md")) if COLUMNS_DIR.exists() else []:
        raw = f.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
        if not m:
            continue
        meta = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        if meta.get("draft") == "true" or (not preview and meta.get("preview_only") == "true"):
            continue
        meta["body"] = m.group(2).strip()
        items.append(meta)
    items.sort(key=lambda c: (c.get("date", ""), c.get("no", "")), reverse=True)
    return items


def md_to_html(md: str) -> str:
    """칼럼용 아주 작은 마크다운 변환기: ## 제목, > 인용, - 목록, 1. 목록, **굵게**, 문단."""
    import re

    def inline(t: str) -> str:
        t = esc(t)
        # 붙어 있어야 자연스러운 말은 줄 끝에서 갈라지지 않게 합니다.
        t = re.sub(r"(조금) (더)|(하고) (싶)|(수) (있|없)|(좋은) (브랜드)|(그러고) (나서)|(을|할) (때)|(는) (일|것|데|힘)(?=[^가-힣]|[이을은는에의과도])",
                   lambda m: "\u00a0".join(g for g in m.groups() if g), t)
        # 닫는 따옴표와 조사(’의, ”는) 사이에서 줄이 바뀌지 않게 합니다.
        t = re.sub(r"([’”])(?=[가-힣])", "\\1\u2060", t)
        t = re.sub(r"\+\+(.+?)\+\+", r"<u>\1</u>", t)
        return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

    def phrases(lines: list) -> str:
        """원고의 줄바꿈은 넓은 화면용입니다. 휴대폰에서는 문장부호로 끝난 줄에서만 줄을 바꾸고,
        문장 중간에서 끊은 줄(br-wide)은 이어 붙입니다. 모양은 theme.css 의 .col-line 이 정합니다."""
        html_out, cur, raw = [], [], []
        for n, l in enumerate(lines):
            cur.append(inline(l))
            raw.append(l.replace("+", "").replace("*", ""))
            plain = l.replace("+", "").replace("*", "").rstrip("\"'’”)」』 ")
            if n + 1 == len(lines) or plain.endswith((".", "?", "!", "…", ",", ":")):
                end = "" if plain.endswith(",") else " col-line--end"
                # 줄이 모두 짧아 휴대폰에도 들어가면 원고의 줄바꿈을 그대로 둡니다.
                if len(cur) > 1 and max(map(len, raw)) <= 26:
                    joined = '<br class="br-line">'.join(f'<span class="col-row">{c}</span>' for c in cur)
                else:
                    br = '<br class="br-wide"> '
                    joined = br.join(cur).replace(f"</u>{br}<u>", br)
                html_out.append(f'<span class="col-line{end}">{joined}</span>')
                cur, raw = [], []
        return '<br class="br-line">'.join(html_out)

    def arrow(t: str) -> str:
        """'마음 → 하는 일' 목록은 휴대폰에서 화살표부터 다음 줄로 내립니다."""
        a, sep, b = t.partition(" → ")
        return f'{a} <span class="col-arrow">→ {b}</span>' if sep else t

    out, block = [], []
    for para in re.split(r"\n\s*\n", md.strip()):
        lines = [l.rstrip() for l in para.splitlines()]
        im = re.match(r"!\[(.*?)\]\((.+?)\)$", lines[0])
        if im and len(lines) == 1:
            cls = ""
            cap = f"<figcaption>{esc(im.group(1))}</figcaption>" if im.group(1) else ""
            out.append(f'<figure{cls}><img src="../{esc(im.group(2))}?v={dt.datetime.now().strftime('%Y%m%d%H%M')}" alt="{esc(im.group(1))}" loading="lazy" width="1600" height="1200">{cap}</figure>')
        elif lines[0].startswith("## "):
            out.append(f"<h2>{inline(lines[0][3:])}</h2>")
        elif all(l.startswith(">") for l in lines):
            out.append("<blockquote>" + '<br class="br-line">'.join(f'<span class="col-line">{inline(l.lstrip("> "))}</span>' for l in lines) + "</blockquote>")
        elif all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{arrow(inline(l[2:]))}</li>" for l in lines) + "</ul>")
        elif all(re.match(r"\d+\. ", l) for l in lines):
            out.append("<ol>" + "".join(f"<li>{inline(re.sub(r'^\d+\. ', '', l))}</li>" for l in lines) + "</ol>")
        else:
            out.append("<p>" + phrases(lines) + "</p>")
    return "\n".join("                " + b for b in out)


def render_columns(src: Path, out: Path, preview: bool) -> list:
    """column.html 목록과 column/<slug>.html 글 페이지를 만듭니다. 템플릿이 없으면 건너뜁니다."""
    tpl = src / "column-post.tpl"
    if not (src / "column.html").exists() or not tpl.exists():
        return []
    cols = load_columns(preview)
    (out / "column-post.tpl").unlink(missing_ok=True)
    rows = []
    for c in cols:
        href = f"column/{c['slug']}.html" if preview else f"/column/{c['slug']}"
        rows.append(
            f'                <li class="column-list__item"><a href="{href}">'
            f'<span class="column-list__no">{esc(c.get("no", ""))}</span>'
            f'<span class="column-list__title">{esc(c["title"])}<small>{esc(c.get("subtitle", ""))}</small></span>'
            f'<span class="column-list__date">{esc(c.get("date", "").replace("-", "."))}</span></a></li>'
        )
    lp = out / "column.html"
    lp.write_text(lp.read_text(encoding="utf-8").replace("<!--COLUMN_LIST-->", "\n".join(rows)), encoding="utf-8")
    (out / "column").mkdir(exist_ok=True)
    t = tpl.read_text(encoding="utf-8")
    for i, c in enumerate(cols):
        nav = []
        if i + 1 < len(cols):
            o = cols[i + 1]
            nav.append(f'<a href="{o["slug"]}{".html" if preview else ""}">← {esc(o["title"])}</a>')
        if i > 0:
            o = cols[i - 1]
            nav.append(f'<a href="{o["slug"]}{".html" if preview else ""}">{esc(o["title"])} →</a>')
        title = f'{c["title"]} — 쉬프터즈 칼럼'
        page = (t.replace("{{TITLE}}", esc(title)).replace("{{DESC}}", esc(c.get("summary", "")))
                 .replace("{{H1}}", esc(c["title"])).replace("{{SUBTITLE}}", esc(c.get("subtitle", "")))
                 .replace("{{NO}}", esc(c.get("no", ""))).replace("{{DATE}}", esc(c.get("date", "").replace("-", ".")))
                 .replace("{{BODY}}", md_to_html(c["body"])).replace("{{NAV}}", "".join(nav))
                 .replace("{{COVER}}", f'            <figure class="column-post__cover"><img src="../{esc(c["cover"])}" alt="" width="1600" height="1200"></figure>' if c.get("cover") else ""))
        import re as _re
        stamp = dt.datetime.now().strftime("%Y%m%d%H%M")
        page = _re.sub(r'((?:href|src)="\.\./(?:css|js)/[^"?]+\.(?:css|js))"', lambda m: f'{m.group(1)}?v={stamp}"', page)
        page = first_paint(page, "../")
        url = f"{BASE}/column/{c['slug']}"
        if preview:
            page = page.replace("</title>", '</title>\n    <meta name="robots" content="noindex,nofollow">', 1)
            for k, v in {"/works": "../works.html", "/about": "../about.html", "/contact": "../contact.html",
                         "/column": "../column.html", "/": "../index.html"}.items():
                page = page.replace(f'href="{k}"', f'href="{v}"')
        else:
            og = BASE + "/" + SITE["og_image"]
            art = {"@context": "https://schema.org", "@type": "Article", "headline": c["title"],
                   "description": c.get("summary", ""), "datePublished": c.get("date", ""),
                   "author": {"@type": "Person", "name": "김나경"},
                   "publisher": {"@type": "Organization", "name": "SHIFTERS"}, "image": og, "mainEntityOfPage": url}
            tags = [f'<link rel="canonical" href="{url}">',
                    f'<meta name="naver-site-verification" content="{SITE["naver_site_verification"]}">',
                    '<meta name="robots" content="index,follow">', '<meta property="og:type" content="article">',
                    '<meta property="og:site_name" content="SHIFTERS 쉬프터즈">',
                    f'<meta property="og:title" content="{esc(title)}">',
                    f'<meta property="og:description" content="{esc(c.get("summary", ""))}">',
                    f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{og}">',
                    '<link rel="alternate" type="application/rss+xml" title="SHIFTERS COLUMN" href="/rss.xml">',
                    '<link rel="icon" href="/favicon.png" type="image/png">',
                    '<script type="application/ld+json">' + json.dumps(art, ensure_ascii=False) + "</script>"]
            page = page.replace("</title>", "</title>\n    " + "\n    ".join(tags), 1)
        (out / "column" / f"{c['slug']}.html").write_text(page, encoding="utf-8")
    return cols


def esc(value: str) -> str:
    return html.escape(value or "", quote=True)


def card_html(item: dict, no: int = 0, numbered: bool = False) -> str:
    title = esc(item["title"])
    poster = esc(item.get("poster") or "")
    video = item.get("video_url") if item.get("has_video") else None
    media = (
        f'<video class="work-card__preview" muted playsinline preload="none" aria-hidden="true" tabindex="-1"\n'
        f'           data-preview-src="{esc(video)}" poster="{poster}"></video>'
        if video
        else f'<img src="{poster}" alt="{title}" loading="lazy">'
        if (ROOT / (item.get("poster") or "_none_")).exists()
        else '<span class="work-card__placeholder">SHIFTERS</span>'
    )
    video_attr = f' data-video="{esc(video)}"' if video else ""
    return f"""<article class="work-card">
  <div class="work-card__media">
    {media}
    <span class="work-card__hint" aria-hidden="true">전체 영상 보기 ↗</span>
  </div>
  <div class="work-card__meta">{f'<span>{no:02d}</span>' if numbered else ''}<span>{esc(item.get("category") or "FILM / REEL")}</span><span>{esc(item["date"])}</span></div>
  <h3 class="work-card__title">{title}</h3>
  <button type="button" class="work-card__open" aria-haspopup="dialog" aria-controls="work-dialog"
          aria-label="{title} 전체 영상 보기"
          data-title="{title}"{video_attr} data-poster="{poster}" data-permalink="{esc(item["permalink"])}"
          data-caption="{esc(item.get("caption") or "")}"
          data-date="{esc(item["date"])}"></button>
</article>"""


def home_thumb(item: dict, no: int) -> str:
    title = esc(item["title"])
    poster = esc(item.get("poster") or "")
    return f"""<a class="arc-thumb" href="/works">
  <div class="arc-thumb__media"><img src="{poster}" alt="{title}" loading="lazy"></div>
  <div class="arc-thumb__meta"><span>No.{no:03d}</span><span>{esc(item["date"])}</span></div>
  <p class="arc-thumb__title">{title}</p>
</a>"""


def first_paint(text: str, root: str) -> str:
    """첫 화면이 어긋나 보이지 않도록 글꼴을 미리 받고, 스크립트가 꺼진 브라우저에서는 메뉴를 펼칩니다."""
    tags = "".join(
        f'<link rel="preload" href="{root}fonts/{name}" as="font" type="font/otf" crossorigin>\n  '
        for name in ("PPTelegraf-Regular.otf", "PPTelegraf-Ultrabold.otf")
    )
    tags += "<noscript><style>.site-nav { display: flex !important; }</style></noscript>\n  "
    return text.replace('<link rel="stylesheet"', tags + '<link rel="stylesheet"', 1)


def seo_head(page: str, text: str) -> str:
    """페이지의 <title>, description 을 읽어 검색·공유용 태그를 만듭니다."""
    import re

    path = PAGES[page]
    url = BASE + ("/" if path == "/" else path)
    title = re.search(r"<title>(.*?)</title>", text, re.S).group(1).strip()
    desc_m = re.search(r'<meta name="description" content="(.*?)">', text)
    desc = desc_m.group(1) if desc_m else SITE["description"]
    og_image = BASE + "/" + SITE["og_image"]

    tags = [
        f'<link rel="canonical" href="{url}">',
        f'<meta name="naver-site-verification" content="{SITE["naver_site_verification"]}">',
        '<meta name="robots" content="index,follow">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="SHIFTERS 쉬프터즈">',
        '<meta property="og:locale" content="ko_KR">',
        f'<meta property="og:title" content="{title}">',
        f'<meta property="og:description" content="{desc}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{og_image}">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<link rel="icon" href="/favicon.png" type="image/png">',
    ]
    if page == "index.html":
        org = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": "SHIFTERS",
            "alternateName": "쉬프터즈",
            "url": BASE + "/",
            "logo": og_image,
            "email": SITE["email"],
            "description": SITE["description"],
            "sameAs": SITE["same_as"],
        }
        tags.append(
            '<script type="application/ld+json">'
            + json.dumps(org, ensure_ascii=False)
            + "</script>"
        )
    return "\n    ".join(tags)


def render_pages(src: Path, out: Path, works: list, preview: bool) -> None:
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(src, out)
    total = len(works)
    for page in PAGES:
        p = out / page
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        if page == "works.html":
            text = text.replace("<!--WORKS_GRID-->", "".join(card_html(i, n + 1, True) for n, i in enumerate(works)))
        if page == "index.html":
            text = text.replace("<!--HOME_WORKS-->", "".join(home_thumb(i, total - n) for n, i in enumerate(works[:4])))
        text = text.replace("<!--WORKS_COUNT-->", str(total))
        # 수정한 디자인이 브라우저 캐시 때문에 늦게 보이지 않도록 버전 표시를 붙입니다.
        import re as _re
        stamp = dt.datetime.now().strftime("%Y%m%d%H%M")
        text = _re.sub(r'((?:href|src)="\./(?:css|js)/[^"?]+\.(?:css|js))"', lambda m: f'{m.group(1)}?v={stamp}"', text)
        text = first_paint(text, "./")
        if preview:
            # 디자인 확인용: 검색엔진 수집 안 함, 하위 경로에서도 열리도록 상대 링크
            text = text.replace("</title>", '</title>\n    <meta name="robots" content="noindex,nofollow">', 1)
            for k, v in {"/works": "works.html", "/about": "about.html", "/contact": "contact.html", "/column": "column.html", "/": "index.html"}.items():
                text = text.replace(f'href="{k}"', f'href="{v}"')
            text = text.replace('src="media/', 'src="../media/').replace('poster="media/', 'poster="../media/').replace('data-poster="media/', 'data-poster="../media/').replace('data-preview-src="media/', 'data-preview-src="../media/').replace('data-video="media/', 'data-video="../media/')
        else:
            text = text.replace("</title>", "</title>\n    " + seo_head(page, text), 1)
        p.write_text(text, encoding="utf-8")
    out_cols = render_columns(src, out, preview)
    if not preview:
        global LIVE_COLUMNS
        LIVE_COLUMNS = out_cols
    if preview:
        js = out / "js" / "works-pagination.js"
        if js.exists():
            t = js.read_text(encoding="utf-8").replace('p === 0 ? "/works" : `/works?page=${p}`', 'p === 0 ? "works.html" : `works.html?page=${p}`')
            js.write_text(t, encoding="utf-8")


def build() -> None:
    works = json.loads(DATA.read_text(encoding="utf-8"))["items"]
    works.sort(key=lambda i: (i["date"], i.get("timestamp") or ""), reverse=True)

    render_pages(SRC, DIST, works, preview=False)
    media = ROOT / "media"
    if media.exists():
        shutil.copytree(media, DIST / "media")
    nxt = ROOT / "src-next"
    if nxt.exists():
        render_pages(nxt, DIST / "preview", works, preview=True)

    today = dt.date.today().isoformat()
    (DIST / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /preview/\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8"
    )
    locs = [(BASE + ("/" if path == "/" else path), today) for page, path in PAGES.items() if (DIST / page).exists()]
    locs += [(f"{BASE}/column/{c['slug']}", c.get("date") or today) for c in LIVE_COLUMNS]
    urls = "\n".join(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n  </url>" for u, d in locs)
    if LIVE_COLUMNS:  # 네이버·구글이 새 칼럼을 빨리 가져가도록 RSS
        from email.utils import format_datetime
        def rfc(d):
            return format_datetime(dt.datetime.fromisoformat(d + "T09:00:00+09:00"))
        items = "".join(
            f"<item><title>{esc(c['title'])}</title><link>{BASE}/column/{c['slug']}</link>"
            f"<guid>{BASE}/column/{c['slug']}</guid><description>{esc(c.get('summary', ''))}</description>"
            f"<pubDate>{rfc(c.get('date') or today)}</pubDate></item>\n" for c in LIVE_COLUMNS)
        (DIST / "rss.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f"<title>SHIFTERS COLUMN</title><link>{BASE}/column</link>"
            "<description>쉬프터즈가 브랜드를 바라보며 하는 생각들</description><language>ko</language>\n"
            f"{items}</channel></rss>\n", encoding="utf-8")
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n",
        encoding="utf-8",
    )
    if SITE.get("custom_domain"):
        (DIST / "CNAME").write_text(SITE["custom_domain"] + "\n", encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")

    # 예전 사이트(대문자) 주소로 들어오면 새 주소로 보내기 — 구글 Soft 404 방지
    for old, new in {"ABOUT": "about", "WORKS": "works", "CONTACT": "contact",
                     "About": "about", "Works": "works", "Contact": "contact"}.items():
        url = SITE["base_url"].rstrip("/") + "/" + new
        (DIST / f"{old}.html").write_text(
            f'<!doctype html><html lang="ko"><head><meta charset="utf-8">'
            f'<title>SHIFTERS</title><link rel="canonical" href="{url}">'
            f'<meta name="robots" content="noindex,follow">'
            f'<meta http-equiv="refresh" content="0; url={url}">'
            f'<script>location.replace("{url}")</script></head>'
            f'<body><a href="{url}">{url}</a></body></html>\n',
            encoding="utf-8",
        )
    print(f"built {len(works)} works -> {DIST}")


if __name__ == "__main__":
    build()
