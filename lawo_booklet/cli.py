from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from lawo_booklet.analyze import DEFAULT_MODEL, analyze
from lawo_booklet.extract import extract_text
from lawo_booklet.render import render_all


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="lawo-booklet",
        description="Convert a finished LAWO Classics e-booklet (PDF/DOCX) into the five LAWO Markdown manuscript files.",
    )
    parser.add_argument("input", type=Path, help="Path to the source e-booklet (.pdf or .docx).")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output directory. Defaults to a subdirectory next to the input named after the catalog.",
    )
    parser.add_argument(
        "--catalog",
        default=None,
        help="LWC#### catalog number. If omitted, Claude tries to detect it from the booklet text.",
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Claude model ID (default: {DEFAULT_MODEL}).")
    parser.add_argument("--api-key", default=None, help="Anthropic API key. Defaults to $ANTHROPIC_API_KEY.")
    parser.add_argument("--no-ocr", action="store_true", help="Disable Tesseract OCR fallback for image-only pages.")
    parser.add_argument(
        "--no-thinking",
        action="store_true",
        help="Disable adaptive thinking on the Claude call (faster, cheaper, lower quality).",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=16000,
        help="Max output tokens for the Claude call (default: 16000).",
    )
    parser.add_argument(
        "--dump-text",
        type=Path,
        default=None,
        help="If set, write the extracted raw text here before sending to Claude (useful for debugging).",
    )
    parser.add_argument(
        "--dump-json",
        type=Path,
        default=None,
        help="If set, write the parsed Booklet object as JSON here for inspection.",
    )

    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"error: input file not found: {args.input}", file=sys.stderr)
        return 2

    print(f"[1/3] Extracting text from {args.input.name}...", file=sys.stderr)
    text = extract_text(args.input, ocr_fallback=not args.no_ocr)
    if not text.strip():
        print("error: no text extracted (and OCR disabled or unavailable)", file=sys.stderr)
        return 3

    if args.dump_text:
        args.dump_text.parent.mkdir(parents=True, exist_ok=True)
        args.dump_text.write_text(text, encoding="utf-8")
        print(f"      raw text → {args.dump_text}", file=sys.stderr)

    catalog_hint = _normalize_catalog(args.catalog)
    print(f"[2/3] Sending {len(text):,} chars to Claude ({args.model})...", file=sys.stderr)
    booklet = analyze(
        text,
        catalog_hint=catalog_hint,
        model=args.model,
        api_key=args.api_key,
        max_tokens=args.max_tokens,
        use_thinking=not args.no_thinking,
    )

    catalog = booklet.catalog or catalog_hint or "LWC????"
    if booklet.catalog is None and catalog_hint:
        booklet.catalog = catalog_hint

    out_dir = args.output or args.input.parent / f"{catalog}_manus"
    if args.dump_json:
        args.dump_json.parent.mkdir(parents=True, exist_ok=True)
        args.dump_json.write_text(
            json.dumps(booklet.model_dump(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"      parsed booklet → {args.dump_json}", file=sys.stderr)

    print(f"[3/3] Rendering Markdown files to {out_dir}...", file=sys.stderr)
    written = render_all(booklet, out_dir)
    for path in written:
        print(f"      ✓ {path}", file=sys.stderr)

    print(f"\nDone. {len(written)} files written to {out_dir}", file=sys.stderr)
    return 0


def _normalize_catalog(value: str | None) -> str | None:
    if not value:
        return None
    match = re.search(r"LWC\s*(\d{4})", value, flags=re.IGNORECASE)
    if match:
        return f"LWC{match.group(1)}"
    return value


if __name__ == "__main__":
    sys.exit(main())
