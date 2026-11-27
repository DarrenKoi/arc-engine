"""docs/reference 의 Markdown 해설을 읽기용 HTML 로 변환한다.

실행: uv run python docs/reference/build_html.py
결과: docs/reference/html/<이름>.html (README.md 는 index.html)

Markdown 원문을 HTML 안에 그대로 넣고 브라우저에서 marked + mermaid(CDN)로 그린다.
그래서 Python 의존성이 없고, md 를 고친 뒤 이 스크립트만 다시 돌리면 된다.
"""

import json
import re
from pathlib import Path

SRC_DIR = Path(__file__).parent
OUT_DIR = SRC_DIR / "html"

PAGE = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root {
  --bg: #fbfaf7; --panel: #ffffff; --text: #1f2328; --muted: #646b75;
  --line: #e2e0d8; --accent: #1f6f5c; --accent-soft: #e4f1ec; --code: #f1efe8;
  --warn: #9a5b00; --warn-soft: #fbf1dc;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15171a; --panel: #1c1f23; --text: #e6e3dc; --muted: #9aa1ab;
    --line: #30343a; --accent: #6fcfb3; --accent-soft: #1d2f2a; --code: #24282d;
    --warn: #f0c070; --warn-soft: #33290f;
  }
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 16px; }
body {
  margin: 0; background: var(--bg); color: var(--text);
  font: 16px/1.75 -apple-system, "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", "Segoe UI", sans-serif;
  word-break: keep-all; overflow-wrap: anywhere;
}
.layout { display: grid; grid-template-columns: 240px minmax(0, 1fr); gap: 40px; max-width: 1180px; margin: 0 auto; padding: 32px 24px 96px; }
nav.toc { position: sticky; top: 24px; align-self: start; font-size: 14px; max-height: calc(100vh - 48px); overflow: auto; }
nav.toc a { display: block; padding: 5px 10px; color: var(--muted); text-decoration: none; border-left: 2px solid var(--line); }
nav.toc a:hover, nav.toc a.on { color: var(--accent); border-left-color: var(--accent); }
nav.toc a.home { border: 0; padding-left: 0; margin-bottom: 12px; font-weight: 600; color: var(--accent); }
nav.toc a.sub { padding-left: 22px; font-size: 13px; }
main { min-width: 0; }
h1 { font-size: 30px; line-height: 1.3; margin: 0 0 24px; text-wrap: balance; }
h2 { font-size: 21px; margin: 56px 0 14px; padding-top: 14px; border-top: 1px solid var(--line); }
h3 { font-size: 17px; margin: 32px 0 10px; }
h4 { font-size: 15px; margin: 24px 0 8px; color: var(--muted); }
p, li { max-width: 74ch; }
a { color: var(--accent); }
code { background: var(--code); padding: 1px 5px; border-radius: 4px; font: 0.88em/1.5 ui-monospace, "SF Mono", Menlo, Consolas, monospace; }
pre { background: var(--code); padding: 14px 16px; border-radius: 8px; overflow-x: auto; }
pre code { background: none; padding: 0; }
blockquote { margin: 16px 0; padding: 8px 16px; border-left: 3px solid var(--accent); background: var(--accent-soft); border-radius: 0 8px 8px 0; }
.tbl { overflow-x: auto; margin: 18px 0; border: 1px solid var(--line); border-radius: 10px; background: var(--panel); }
table { border-collapse: collapse; width: 100%; font-size: 14.5px; line-height: 1.6; }
th, td { padding: 9px 13px; text-align: left; vertical-align: top; border-bottom: 1px solid var(--line); }
th { background: var(--accent-soft); font-weight: 600; white-space: nowrap; }
tr:last-child td { border-bottom: 0; }
td { font-variant-numeric: tabular-nums; }
.meta td:first-child { width: 120px; color: var(--muted); white-space: nowrap; }
.meta th { display: none; }
figure.dia { margin: 22px 0; padding: 18px; background: var(--panel); border: 1px solid var(--line); border-radius: 12px; overflow-x: auto; text-align: center; }
figure.dia svg { max-width: 100%; height: auto; }
figure.dia figcaption { font-size: 12px; color: var(--muted); text-align: left; margin-bottom: 8px; letter-spacing: .04em; }
section.lead { background: var(--accent-soft); border-radius: 12px; padding: 4px 22px 10px; margin: 28px 0; }
section.lead h2 { border: 0; margin-top: 14px; padding-top: 0; color: var(--accent); font-size: 14px; letter-spacing: .04em; }
section.lead p { font-size: 18px; line-height: 1.7; margin: 6px 0 12px; }
section.caution { background: var(--warn-soft); border-radius: 12px; padding: 4px 22px 10px; margin: 40px 0 0; }
section.caution h2 { border: 0; margin-top: 14px; padding-top: 0; color: var(--warn); }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 12px; margin: 16px 0 8px; }
.card { display: block; padding: 14px 16px; background: var(--panel); border: 1px solid var(--line); border-radius: 12px; text-decoration: none; color: var(--text); }
.card:hover { border-color: var(--accent); }
.card b { display: block; color: var(--accent); margin-bottom: 4px; }
.card span { display: block; font-size: 13.5px; line-height: 1.55; color: var(--muted); }
.card em { display: block; font-style: normal; font-size: 12px; color: var(--muted); margin-bottom: 6px; }
@media (max-width: 860px) {
  .layout { grid-template-columns: 1fr; gap: 0; padding: 20px 16px 72px; }
  nav.toc { position: static; max-height: none; margin-bottom: 24px; display: flex; flex-wrap: wrap; gap: 4px 6px; }
  nav.toc a { border: 1px solid var(--line); border-radius: 999px; padding: 3px 10px; }
  nav.toc a.sub { display: none; }
  h1 { font-size: 24px; }
}
@media print { nav.toc { display: none; } .layout { display: block; } }
</style>
</head>
<body>
<div class="layout">
  <nav class="toc" id="toc"></nav>
  <main id="doc"></main>
</div>
<script id="src" type="application/json">__MD__</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/mermaid/10.9.1/mermaid.min.js"></script>
<script>
const IS_INDEX = __IS_INDEX__;
const md = JSON.parse(document.getElementById('src').textContent);
const doc = document.getElementById('doc');
// 수치 범위의 ~ 가 취소선으로 바뀌지 않게 del 태그를 되돌린다
doc.innerHTML = marked.parse(md, { gfm: true }).replace(/<\\/?del>/g, '~');

// 문서 간 링크를 html 로 돌린다
doc.querySelectorAll('a[href]').forEach(a => {
  const h = a.getAttribute('href');
  if (/^https?:/.test(h)) { a.target = '_blank'; a.rel = 'noopener'; return; }
  if (/\\.md(#.*)?$/.test(h)) a.setAttribute('href', h.replace(/README\\.md/, 'index.md').replace(/\\.md/, '.html'));
});

// 표: 가로 스크롤 상자, 첫 표(논문 정보)는 meta
doc.querySelectorAll('table').forEach((t, i) => {
  const w = document.createElement('div'); w.className = 'tbl';
  if (!IS_INDEX && i === 0) w.classList.add('meta');
  t.replaceWith(w); w.appendChild(t);
});

// h2 단위로 section 을 만들고 목차를 만든다
const toc = document.getElementById('toc');
if (!IS_INDEX) toc.insertAdjacentHTML('beforeend', '<a class="home" href="index.html">&larr; 논문 목록</a>');
let n = 0;
[...doc.querySelectorAll('h2')].forEach(h => {
  const sec = document.createElement('section');
  sec.id = 's' + (++n);
  const title = h.textContent.trim();
  if (title === '한 줄 요약') sec.className = 'lead';
  if (title === '확인하지 못한 것' || title === '검증 상태') sec.className = 'caution';
  h.before(sec);
  let el = h;
  while (el && !(el !== h && el.tagName === 'H2')) { const nx = el.nextSibling; sec.appendChild(el); el = nx; }
  toc.insertAdjacentHTML('beforeend', `<a href="#${sec.id}">${title}</a>`);
  sec.querySelectorAll('h3').forEach(h3 => {
    h3.id = 's' + (++n);
    toc.insertAdjacentHTML('beforeend', `<a class="sub" href="#${h3.id}">${h3.textContent.trim()}</a>`);
  });
});

// 색인: 문서 표를 카드로 바꾼다
if (IS_INDEX) {
  doc.querySelectorAll('.tbl').forEach(w => {
    const rows = [...w.querySelectorAll('tbody tr')];
    if (!rows.length || !rows.every(r => r.querySelector('td a[href$=".html"]'))) return;
    const cards = document.createElement('div'); cards.className = 'cards';
    rows.forEach(r => {
      const [a, paper, key] = r.children;
      const link = a.querySelector('a');
      cards.insertAdjacentHTML('beforeend',
        `<a class="card" href="${link.getAttribute('href')}"><b>${paper.textContent.replace(/\\s*\\(.*\\)$/, '')}</b><em>${(paper.textContent.match(/\\((.*)\\)$/) || ['', ''])[1]}</em><span>${key.innerHTML}</span></a>`);
    });
    w.replaceWith(cards);
  });
}

// Mermaid 를 그림으로
const dark = matchMedia('(prefers-color-scheme: dark)').matches;
mermaid.initialize({ startOnLoad: false, theme: dark ? 'dark' : 'neutral', securityLevel: 'strict', flowchart: { useMaxWidth: true, htmlLabels: true } });
let k = 0;
doc.querySelectorAll('pre > code.language-mermaid').forEach(c => {
  const fig = document.createElement('figure'); fig.className = 'dia';
  fig.innerHTML = `<figcaption>그림 ${++k}</figcaption><div class="mermaid"></div>`;
  fig.querySelector('.mermaid').textContent = c.textContent;
  c.parentElement.replaceWith(fig);
});
mermaid.run({ querySelector: '.mermaid' }).catch(e => console.error('[ERROR] mermaid', e));

// 읽는 위치를 목차에 표시
const links = [...toc.querySelectorAll('a[href^="#"]')];
const io = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return;
  links.forEach(l => l.classList.toggle('on', l.getAttribute('href') === '#' + e.target.id));
}), { rootMargin: '0px 0px -70% 0px' });
doc.querySelectorAll('section[id], h3[id]').forEach(s => io.observe(s));
</script>
</body>
</html>
"""


def build():
    """md 파일마다 html 한 장을 만든다. 만든 파일 수를 돌려준다."""
    OUT_DIR.mkdir(exist_ok=True)
    count = 0
    for src in sorted(SRC_DIR.glob("*.md")):
        if src.name.startswith("_"):
            continue
        text = src.read_text(encoding="utf-8")
        title = re.sub(r"^#\s*", "", text.splitlines()[0]).split(":")[0].strip()
        is_index = src.name == "README.md"
        # </script> 로 스크립트 블록이 끊기지 않게 "</" 를 이스케이프한다
        payload = json.dumps(text, ensure_ascii=False).replace("</", "<\\/")
        html = (
            PAGE.replace("__TITLE__", title)
            .replace("__IS_INDEX__", "true" if is_index else "false")
            .replace("__MD__", payload)
        )
        out = OUT_DIR / ("index.html" if is_index else src.stem + ".html")
        out.write_text(html, encoding="utf-8")
        count += 1
    return count


if __name__ == "__main__":
    print(f"[INFO] html {build()}개 생성: {OUT_DIR}")
