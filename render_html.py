#!/usr/bin/env python3
"""render_html.py — standalone HTML theory renderer (REQUIREMENTS.md §5.3).

Replaces Quarto entirely: converts each validated ``theory_notes/<chXX>.md``
into a self-contained ``05_standalone_html/<chXX>.html`` page with

* responsive typography CSS inlined in a ``<style>`` block (works from
  ``file://`` with zero external stylesheet dependencies),
* LaTeX math (``$...$`` / ``$$...$$``) protected from Markdown mangling and
  rendered client-side by KaTeX (CDN),
* Colab launch badges preserved verbatim,
* an optional link to the compiled ``04_web_port/<chXX>/index.html`` scene
  when Stage 5 has produced one,
* a root ``05_standalone_html/index.html`` chapter index.

CLI: ``python render_html.py [<chXX>] [--all]``. Every rendered page is
gated immediately after writing by ``validators.validate_standalone_html``.

Exit codes: 0 = all requested pages rendered and gated; 1 = any failure
(missing source, zero-code violation, or post-render gate failure).
"""

from __future__ import annotations

import argparse
import html as html_mod
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import validators  # noqa: E402  (path bootstrap above)

# KREYSZIG_HOME keeps the E2E/hermetic test runs off the real repo state,
# mirroring pipeline_state.py.
ROOT = Path(os.environ.get("KREYSZIG_HOME", str(REPO)))
THEORY_DIR = ROOT / "theory_notes"
OUT_DIR = ROOT / "05_standalone_html"
WEB_PORT_ROOT = ROOT / "04_web_port"

KATEX_VERSION = "0.16.11"
KATEX_CSS = f"https://cdn.jsdelivr.net/npm/katex@{KATEX_VERSION}/dist/katex.min.css"
KATEX_JS = f"https://cdn.jsdelivr.net/npm/katex@{KATEX_VERSION}/dist/katex.min.js"
KATEX_AUTO = (
    f"https://cdn.jsdelivr.net/npm/katex@{KATEX_VERSION}"
    "/dist/contrib/auto-render.min.js"
)

# ---------------------------------------------------------------------------
# Math protection (§5.3: preserve $...$ / $$...$$ before Markdown conversion)
# ---------------------------------------------------------------------------

_MATH_BLOCK_RE = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)
_MATH_INLINE_RE = re.compile(r"\$([^\$\n]+?)\$")
_TOKEN = "@@KREYSZIG_MATH_{}@@"


def protect_math(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Replace LaTeX math with Markdown-inert tokens.

    Returns (text, [(kind, source), ...]) where kind is ``block`` ($$) or
    ``inline`` ($). Block math is matched first so nested ``$`` signs inside
    display equations survive; inline math must stay on one line and must
    not contain ``$``.
    """
    maths: list[tuple[str, str]] = []

    def _sub_block(m: re.Match) -> str:
        maths.append(("block", m.group(1)))
        return _TOKEN.format(len(maths) - 1)

    def _sub_inline(m: re.Match) -> str:
        maths.append(("inline", m.group(1)))
        return _TOKEN.format(len(maths) - 1)

    text = _MATH_BLOCK_RE.sub(_sub_block, text)
    text = _MATH_INLINE_RE.sub(_sub_inline, text)
    return text, maths


def restore_math(body_html: str, maths: list[tuple[str, str]]) -> str:
    """Swap tokens back into KaTeX-renderable fragments.

    Math source is HTML-escaped (so ``<``/``&`` are valid markup) but left
    verbatim otherwise — KaTeX auto-render reads textContent, which decodes
    the entities, so underscores and asterisks inside math are never mangled
    into Markdown emphasis.
    """
    for i, (kind, content) in enumerate(maths):
        esc = html_mod.escape(content, quote=False)
        if kind == "block":
            frag = f'<div class="math-block">$$\n{esc}\n$$</div>'
        else:
            frag = f'<span class="math-inline">${esc}$</span>'
        body_html = body_html.replace(_TOKEN.format(i), frag)
    return body_html


# ---------------------------------------------------------------------------
# Page assembly
# ---------------------------------------------------------------------------

_CSS = """
:root {
  --fg: #1c1e26; --bg: #fdfdfc; --accent: #2456a4; --muted: #667085;
  --border: #e4e7ec; --soft: #f4f6fa;
}
@media (prefers-color-scheme: dark) {
  :root {
    --fg: #e6e8ef; --bg: #14151d; --accent: #8ab0f0; --muted: #98a2b3;
    --border: #2b2e3d; --soft: #1d1f2b;
  }
}
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--bg); color: var(--fg);
  font-family: Georgia, "Times New Roman", "Songti SC", serif;
  line-height: 1.65; font-size: 17px;
}
main { max-width: 46rem; margin: 0 auto; padding: 2.5rem 1.25rem 4rem; }
h1, h2, h3, h4, h5, h6 {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica,
               Arial, sans-serif;
  line-height: 1.25; margin: 2em 0 0.6em;
}
h1 {
  font-size: 1.9em; margin-top: 0; padding-bottom: 0.3em;
  border-bottom: 2px solid var(--accent);
}
h2 { font-size: 1.45em; color: var(--accent); }
h3 { font-size: 1.15em; }
a { color: var(--accent); }
blockquote {
  margin: 1.2em 0; padding: 0.4em 1.1em; color: var(--muted);
  border-left: 4px solid var(--accent); background: var(--soft);
}
table { border-collapse: collapse; margin: 1.2em 0; max-width: 100%; }
th, td { border: 1px solid var(--border); padding: 0.4em 0.75em; }
th { background: var(--soft); }
hr { border: none; border-top: 1px solid var(--border); margin: 2.5em 0; }
.math-block { overflow-x: auto; padding: 0.6em 0; text-align: center; }
.math-inline { white-space: nowrap; }
img[src*="colab"] { vertical-align: middle; height: 20px; }
p.badges { margin: 1.4em 0; }
.webport {
  margin: 1.6em 0; padding: 0.7em 1em; background: var(--soft);
  border: 1px solid var(--border); border-radius: 8px;
  font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif;
}
footer {
  margin-top: 3.5em; padding-top: 1em; border-top: 1px solid var(--border);
  color: var(--muted); font-size: 0.85em;
  font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif;
}
"""

_KATEX_BOOTSTRAP = (
    f'<script defer src="{KATEX_JS}"></script>\n'
    f'<script defer src="{KATEX_AUTO}" onload="renderMathInElement('
    "document.body, {"
    "delimiters: [{left: '$$', right: '$$', display: true}, "
    "{left: '$', right: '$', display: false}], "
    "throwOnError: false});\"></script>"
)


def _atomic_write(path: Path, text: str) -> None:
    """§1.5-style crash-safe write: .tmp then os.replace()."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _first_heading(md_text: str) -> str | None:
    m = re.search(r"^#\s+(.+?)\s*$", md_text, re.MULTILINE)
    return m.group(1) if m else None


def _page(title: str, body_html: str, *, with_katex: bool = True) -> str:
    katex_head = ""
    if with_katex:
        katex_head = (
            f'<link rel="stylesheet" href="{KATEX_CSS}" '
            'crossorigin="anonymous">\n'
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html_mod.escape(title)}</title>
<style>{_CSS}</style>
{katex_head}{_KATEX_BOOTSTRAP if with_katex else ""}
</head>
<body>
<main>
{body_html}
<footer>Generated by render_html.py — standalone theory page, zero Quarto.</footer>
</main>
</body>
</html>
"""


def render_chapter_html(chapter: str, md_text: str) -> str:
    """Convert one theory note's Markdown into the standalone page body+shell."""
    import markdown as md_lib

    title = _first_heading(md_text) or chapter
    # 1. Protect LaTeX math from Markdown mangling (§5.3).
    protected, maths = protect_math(md_text)
    # 2. Markdown -> HTML (math tokens are inert to the converter).
    body = md_lib.markdown(protected, extensions=["tables", "sane_lists"])
    # 3. Restore math as KaTeX-renderable, HTML-escaped fragments.
    body = restore_math(body, maths)
    # 4. Optional link to a compiled Stage 5 web port (§5.3).
    web_index = WEB_PORT_ROOT / chapter / "index.html"
    if web_index.exists():
        body += (
            f'\n<p class="webport"><a href="../04_web_port/{chapter}/index.html">'
            "&#9654; Open the interactive 3D web port for this chapter</a></p>"
        )
    return _page(title, body)


def render_index_html() -> str:
    """Root chapter index listing every rendered chapter page."""
    pages = sorted(
        p.stem for p in OUT_DIR.glob("*.html") if p.stem != "index"
    )
    items = []
    for ch in pages:
        note = THEORY_DIR / f"{ch}.md"
        label = ch
        if note.exists():
            heading = _first_heading(note.read_text(encoding="utf-8",
                                                       errors="replace"))
            if heading:
                label = f"{ch} &mdash; {html_mod.escape(heading)}"
        items.append(f'<li><a href="{ch}.html">{label}</a></li>')
    body = (
        "<h1>Kreyszig Visual Lab — Theory Notes</h1>\n"
        "<p>Standalone, self-contained HTML pages. Math renders via KaTeX; "
        "notebooks execute in Google Colab.</p>\n<ul>\n"
        + "\n".join(items)
        + "\n</ul>"
    )
    return _page("Kreyszig Visual Lab — Theory Index", body, with_katex=False)


# ---------------------------------------------------------------------------
# Driver + post-render gate (§5.3)
# ---------------------------------------------------------------------------

def render_one(chapter: str) -> bool:
    """Render theory_notes/<ch>.md -> 05_standalone_html/<ch>.html, gated."""
    src = THEORY_DIR / f"{chapter}.md"
    out = OUT_DIR / f"{chapter}.html"
    if not src.exists():
        print(f"[render-html] ERROR: theory note not found: {src}",
              file=sys.stderr)
        return False

    md_text = src.read_text(encoding="utf-8", errors="replace")
    if validators.has_fenced_code_blocks(md_text):
        print(
            f"[render-html] ERROR: {src} contains fenced code blocks — "
            "zero-code rule (AGENTS.md §1) violated; refusing to render.",
            file=sys.stderr,
        )
        return False

    _atomic_write(out, render_chapter_html(chapter, md_text))
    ok, errors = validators.validate_standalone_html(out, src)
    if not ok:
        for err in errors:
            print(f"[render-html] ERROR: {err}", file=sys.stderr)
        return False
    print(f"[render-html] {chapter}: {out} — gate PASS")
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="render_html.py",
        description="Render theory_notes/*.md into standalone HTML "
                    "(no Quarto).",
    )
    ap.add_argument("chapter", nargs="?", default=None,
                    help="chapter id, e.g. ch01")
    ap.add_argument("--all", action="store_true",
                    help="render every theory note in theory_notes/")
    args = ap.parse_args(argv)

    if args.all:
        chapters = sorted(p.stem for p in THEORY_DIR.glob("*.md")) \
            if THEORY_DIR.exists() else []
        if not chapters:
            print(f"[render-html] ERROR: no theory notes in {THEORY_DIR}",
                  file=sys.stderr)
            return 1
    elif args.chapter:
        chapters = [args.chapter]
    else:
        ap.print_usage(sys.stderr)
        print("[render-html] ERROR: specify a chapter or --all",
              file=sys.stderr)
        return 1

    failures = [ch for ch in chapters if not render_one(ch)]
    # Regenerate the root index from whatever is now rendered (§5.3).
    _atomic_write(OUT_DIR / "index.html", render_index_html())
    print(f"[render-html] index: {OUT_DIR / 'index.html'} "
          f"({len(list(OUT_DIR.glob('ch*.html')))} chapters listed)")
    if failures:
        print(f"[render-html] FAILED chapters: {', '.join(failures)}",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())