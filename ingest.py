"""Stage 0 ingestion: PDF -> per-chapter Markdown + manifest telemetry.

REQUIREMENTS.md §5.1:
  * CLI: python ingest.py <pdf_path> [--prefix "Chapter"]
         python ingest.py <pdf_path> --chapter ch01 --pages 28-71
  * Base64 prevention: pymupdf4llm.to_markdown(str(out_pdf), write_images=False)
  * Heading normalization: section boundaries normalized to '## ' and the
    detected section-heading regex recorded in 01_chapters/manifest.json.
  * Chapter-size telemetry: char_count (ground truth) and
    est_tokens = char_count // 4 recorded per chapter.
  * Post-ingestion gate: validators.validate_chapter_md on every output.

The source PDF and 01_chapters/ are gitignored (copyright hygiene, §1.8).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import pymupdf
import pymupdf4llm

import validators

REPO_ROOT = Path(__file__).resolve().parent
SUBSET_DIR = REPO_ROOT / "00_raw_pdf" / "subsets"
CHAPTERS_DIR = REPO_ROOT / "01_chapters"
MANIFEST_PATH = CHAPTERS_DIR / "manifest.json"

# Section headings look like "1.1 Basic Concepts. Modeling" (level-3 TOC
# entries). pymupdf4llm heading levels vary across chapters, and the textbook
# styles section numbers with strikethrough markup (e.g. "## ~~1.1~~ Basic
# Concepts"), so we detect and normalize rather than assume.
SECTION_LINE_RE = re.compile(r"^(#{1,6})\s*(?:~~)?(\d+\.\d+)(?:~~)?\s+(\S.*)$")
CHAPTER_TITLE_RE = re.compile(r"^#{1,6}\s*(?:~~)?\s*C\s*H\s*A\s*P\s*T\s*E\s*R\s*(?:~~)?\s*\d*", re.IGNORECASE)
TOC_CHAPTER_RE = re.compile(r"^Chapter\s+(\d+)\s*:\s*(.+)$", re.IGNORECASE)


# ---------------------------------------------------------------------------
# PDF -> chapter page ranges
# ---------------------------------------------------------------------------

def discover_chapters(pdf_path: Path) -> list[dict]:
    """Detect chapters from the PDF outline (TOC). Returns page ranges."""
    doc = pymupdf.open(str(pdf_path))
    toc = doc.get_toc()
    doc.close()

    chapters: list[dict] = []
    for i, (level, title, page) in enumerate(toc):
        m = TOC_CHAPTER_RE.match(title.strip())
        if not m or level < 2:
            continue
        # Chapter ends where the next level<=2 outline entry begins.
        end_page = pdf_page_count(pdf_path)
        for level2, _title2, page2 in toc[i + 1 :]:
            if level2 <= 2 and TOC_CHAPTER_RE.match(_title2.strip()):
                end_page = page2 - 1
                break
            if level2 <= 1 and page2 > page:
                end_page = page2 - 1
                break
        chapters.append(
            {
                "num": int(m.group(1)),
                "title": title.strip(),
                "pdf_start": page,
                "pdf_end": end_page,
            }
        )
    return chapters


def pdf_page_count(pdf_path: Path) -> int:
    doc = pymupdf.open(str(pdf_path))
    n = doc.page_count
    doc.close()
    return n


def parse_page_range(spec: str) -> tuple[int, int]:
    """Parse '28-71' (1-based inclusive) into (start, end)."""
    m = re.fullmatch(r"\s*(\d+)\s*-\s*(\d+)\s*", spec)
    if not m:
        raise argparse.ArgumentTypeError(f"Invalid page range: {spec!r} (expected e.g. 28-71)")
    start, end = int(m.group(1)), int(m.group(2))
    if start < 1 or end < start:
        raise argparse.ArgumentTypeError(f"Invalid page range: {spec!r}")
    return start, end


# ---------------------------------------------------------------------------
# Extraction + normalization
# ---------------------------------------------------------------------------

def extract_chapter_pdf(pdf_path: Path, start: int, end: int, chapter_id: str) -> Path:
    """Write a per-chapter subset PDF (1-based inclusive page range)."""
    SUBSET_DIR.mkdir(parents=True, exist_ok=True)
    out_pdf = SUBSET_DIR / f"{chapter_id}.pdf"
    doc = pymupdf.open(str(pdf_path))
    subset = pymupdf.open()
    subset.insert_pdf(doc, from_page=start - 1, to_page=end - 1)
    subset.save(str(out_pdf))
    subset.close()
    doc.close()
    return out_pdf


def normalize_headings(md_text: str) -> tuple[str, str | None]:
    """Normalize section boundaries to '## '.

    Returns (normalized_text, detected_section_heading_regex or None).
    Also ensures the chapter title stays a single '# ' heading.
    """
    detected: str | None = None
    lines = md_text.splitlines()
    out_lines: list[str] = []

    for line in lines:
        m = SECTION_LINE_RE.match(line)
        if m:
            hashes, num, title = m.group(1), m.group(2), m.group(3)
            if detected is None:
                detected = rf"^##\s+{re.escape(num)}\s"
            out_lines.append(f"## {num} {title}")
        elif CHAPTER_TITLE_RE.match(line):
            # Normalize the spaced/strikethrough chapter title to '# Chapter N'.
            m_num = re.search(r"(\d+)", line)
            num = m_num.group(1) if m_num else "?"
            out_lines.append(f"# Chapter {num}")
        else:
            out_lines.append(line)

    return "\n".join(out_lines), detected


def ingest_chapter(
    pdf_path: Path,
    chapter_id: str,
    title: str,
    start: int,
    end: int,
) -> dict:
    """Extract, convert, normalize, validate, and write one chapter."""
    out_pdf = extract_chapter_pdf(pdf_path, start, end, chapter_id)

    # Base64 prevention contract: write_images=False, file-path input.
    md_text = pymupdf4llm.to_markdown(str(out_pdf), write_images=False)

    md_text, detected_heading_re = normalize_headings(md_text)

    CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)
    out_md = CHAPTERS_DIR / f"{chapter_id}.md"
    tmp = out_md.with_suffix(".md.tmp")
    tmp.write_text(md_text, encoding="utf-8")
    tmp.replace(out_md)  # atomic

    entry = {
        "id": chapter_id,
        "title": title,
        "pdf_start": start,
        "pdf_end": end,
        "path": str(out_md.relative_to(REPO_ROOT)),
        "char_count": len(md_text),
        "est_tokens": len(md_text) // 4,
        "section_heading_regex": detected_heading_re,
    }

    # Post-ingestion gate (REQUIREMENTS.md §5.1).
    passed, errors = validators.validate_chapter_md(out_md)
    entry["validated"] = passed
    entry["validation_errors"] = errors
    return entry


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------

def load_manifest() -> dict:
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {"source_pdf": None, "chapters": {}}


def save_manifest(manifest: dict, pdf_path: Path) -> None:
    manifest["source_pdf"] = str(pdf_path)
    manifest["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)
    tmp = MANIFEST_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(MANIFEST_PATH)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ingest Kreyszig PDF into per-chapter markdown.")
    parser.add_argument("pdf_path", type=Path, help="Path to the source PDF")
    parser.add_argument(
        "--prefix",
        default=None,
        help='Filter auto-detected chapters by TOC title prefix (e.g. "Chapter 1").',
    )
    parser.add_argument("--chapter", default=None, help="Manual mode: chapter id, e.g. ch01")
    parser.add_argument(
        "--pages",
        type=parse_page_range,
        default=None,
        help="Manual mode: 1-based inclusive PDF page range, e.g. 28-71",
    )
    args = parser.parse_args(argv)

    pdf_path = args.pdf_path.resolve()
    if not pdf_path.exists():
        print(f"ERROR: PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    manifest = load_manifest()

    if args.chapter or args.pages:
        if not (args.chapter and args.pages):
            parser.error("--chapter and --pages must be used together (manual mode)")
        chapter_id = args.chapter.lower()
        if not re.fullmatch(r"ch\d{2}", chapter_id):
            parser.error(f"--chapter must look like ch01, got {args.chapter!r}")
        jobs = [
            {
                "id": chapter_id,
                "title": f"{args.chapter} (manual)",
                "pdf_start": args.pages[0],
                "pdf_end": args.pages[1],
            }
        ]
    else:
        chapters = discover_chapters(pdf_path)
        if not chapters:
            print("ERROR: no 'Chapter N:' outline entries found in PDF", file=sys.stderr)
            return 1
        if args.prefix:
            chapters = [c for c in chapters if c["title"].startswith(args.prefix)]
            if not chapters:
                print(f"ERROR: no chapters match prefix {args.prefix!r}", file=sys.stderr)
                return 1
        jobs = [
            {
                "id": f"ch{c['num']:02d}",
                "title": c["title"],
                "pdf_start": c["pdf_start"],
                "pdf_end": c["pdf_end"],
            }
            for c in chapters
        ]

    exit_code = 0
    for job in jobs:
        print(f"Ingesting {job['id']} ({job['title']}) pages {job['pdf_start']}-{job['pdf_end']} ...")
        entry = ingest_chapter(pdf_path, job["id"], job["title"], job["pdf_start"], job["pdf_end"])
        manifest["chapters"][job["id"]] = entry
        status = "OK" if entry["validated"] else "FAILED GATE"
        print(
            f"  -> {entry['path']}: {entry['char_count']} chars, "
            f"est_tokens={entry['est_tokens']}, section_re={entry['section_heading_regex']!r} [{status}]"
        )
        for err in entry["validation_errors"]:
            print(f"     ERROR: {err}", file=sys.stderr)
        if not entry["validated"]:
            exit_code = 1

    save_manifest(manifest, pdf_path)
    print(f"Manifest written to {MANIFEST_PATH.relative_to(REPO_ROOT)}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())