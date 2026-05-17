from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from lawo_booklet.schema import Booklet


def render_all(booklet: Booklet, out_dir: Path) -> list[Path]:
    """Render a Booklet into the five LAWO manuscript Markdown files.

    Returns the list of paths written.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    cat = booklet.catalog or "LWC????"

    written: list[Path] = []
    written.append(_write(out_dir / f"{cat} Booklet Manus v1.md", _render_manus(booklet, cat)))
    written.append(_write(out_dir / f"{cat} - Sporliste.md", _render_sporliste(booklet, cat)))
    written.append(_write(out_dir / f"{cat} - TOC.md", _render_toc(booklet, cat)))
    written.append(_write(out_dir / f"{cat} - Credits and Musicians.md", _render_credits(booklet, cat)))
    for artist in booklet.artists:
        slug = _slug(artist.name)
        written.append(_write(out_dir / f"{cat}_Bio_-_{slug}.md", _render_bio(artist, cat)))
    return written


def _write(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    return path


def _slug(name: str) -> str:
    cleaned = re.sub(r"[^\w\s-]", "", name, flags=re.UNICODE)
    return re.sub(r"\s+", "_", cleaned.strip())


def _render_manus(b: Booklet, cat: str) -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    lines: list[str] = []
    lines.append(f"# {cat} — {b.album_title}")
    lines.append("")
    lines.append(f"*Booklet manuscript generated {today}.*")
    lines.append("")

    lines.append("## EDITOR'S NOTE — VERIFICATION STATUS")
    lines.append("")
    if b.notes_for_editor:
        for note in b.notes_for_editor:
            lines.append(f"- ⚠️ {note}")
    else:
        lines.append("- ✓ No open issues flagged.")
    lines.append("")

    lines.append("## TRACK LISTING")
    lines.append("")
    if b.composers:
        names = ", ".join(_composer_label(c) for c in b.composers)
        lines.append(f"**Composer(s):** {names}")
        lines.append("")
    current_work: str | None = None
    for t in b.tracks:
        if t.work and t.work != current_work:
            lines.append(f"### {t.work}")
            lines.append("")
            current_work = t.work
        line = f"{t.number}. **{t.title}**"
        if t.movement_marking:
            line += f" — *{t.movement_marking}*"
        if t.duration:
            line += f"  `[{t.duration}]`"
        lines.append(line)
        if t.poet:
            lines.append(f"   - *Text: {t.poet}*")
        if t.artists:
            lines.append(f"   - Performed by: {', '.join(t.artists)}")
        if t.isrc:
            lines.append(f"   - ISRC: {t.isrc}")
    lines.append("")
    if b.total_time:
        lines.append(f"**Total time:** {b.total_time}")
        lines.append("")

    lines.append("## LINER NOTES")
    lines.append("")
    if b.liner_notes_en:
        lines.append(b.liner_notes_en.strip())
    else:
        lines.append("*[English liner notes not present in source — to be added.]*")
    lines.append("")
    author = b.credits.liner_notes_author
    if author:
        lines.append(f"— {author}")
        lines.append("")

    lines.append("## BIOS")
    lines.append("")
    for a in b.artists:
        lines.append(f"### {a.name}, {a.instrument}")
        lines.append("")
        if a.bio:
            lines.append(a.bio.strip())
        else:
            lines.append("*[Bio not present in source — placeholder.]*")
        lines.append("")

    lines.append("## CREDITS")
    lines.append("")
    lines.extend(_credits_lines(b))
    lines.append("")

    lines.append("## INTERNT — IKKE FOR TRYKK")
    lines.append("")
    lines.append("### Status")
    lines.append(f"- ✓ {len(b.tracks)} tracks extracted")
    if b.total_time:
        lines.append(f"- ✓ Total time noted: {b.total_time}")
    lines.append(f"- ✓ {len(b.artists)} artists with bios")
    lines.append("")
    lines.append("### Åpne punkter")
    if b.notes_for_editor:
        for note in b.notes_for_editor:
            lines.append(f"- ⚠️ {note}")
    else:
        lines.append("- (ingen flagget)")
    lines.append("")
    lines.append("### Markedsmuligheter")
    if b.market_angles:
        for angle in b.market_angles:
            lines.append(f"- {angle}")
    else:
        lines.append("- (legges til av redaktør)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("**— SLETT DENNE SIDEN FØR EKSPORT TIL PDF —**")
    lines.append("")
    return "\n".join(lines)


def _composer_label(c) -> str:
    if c.lifespan:
        return f"{c.name} ({c.lifespan})"
    return c.name


def _render_sporliste(b: Booklet, cat: str) -> str:
    lines: list[str] = []
    lines.append(f"# {cat} — Sporliste")
    lines.append("")
    if b.composers:
        for c in b.composers:
            lines.append(f"**{_composer_label(c)}**")
        lines.append("")
    lines.append(f"## {b.album_title}")
    lines.append("")
    if b.artists:
        for a in b.artists:
            lines.append(f"- {a.name}, *{a.instrument}*")
        lines.append("")

    current_work: str | None = None
    for t in b.tracks:
        if t.work and t.work != current_work:
            lines.append("")
            lines.append(f"**{t.work}**")
            lines.append("")
            current_work = t.work
        line = f"{t.number}. {t.title}"
        if t.movement_marking:
            line += f" — *{t.movement_marking}*"
        if t.duration:
            line += f"  {t.duration}"
        lines.append(line)
        if t.poet:
            lines.append(f"   *(Text: {t.poet})*")
    lines.append("")
    if b.total_time:
        lines.append(f"**TT {b.total_time}**")
        lines.append("")
    return "\n".join(lines)


def _render_toc(b: Booklet, cat: str) -> str:
    lines: list[str] = []
    lines.append(f"# {cat} — TOC (Pyramix format)")
    lines.append("")
    lines.append("```")
    header = f"{'Track':<6}{'Idx':<5}{'Start':<10}{'ISRC':<16}{'Length':<8}Title"
    lines.append(header)
    lines.append("-" * len(header))
    accumulated_seconds = 0
    for t in b.tracks:
        track_id = f"{t.number:03d}"
        start = _seconds_to_clock(accumulated_seconds)
        length = t.duration or "??:??"
        isrc = t.isrc or "—"
        full_title = f"{t.work} — {t.title}" if t.work else t.title
        lines.append(f"{track_id:<6}{'000':<5}{start:<10}{isrc:<16}{length:<8}{full_title}")
        lines.append(f"{track_id:<6}{'001':<5}{start:<10}{'':<16}{'':<8}")
        accumulated_seconds += _parse_duration_to_seconds(t.duration)
    lines.append("-" * len(header))
    lines.append(f"AA total: {_seconds_to_clock(accumulated_seconds)}")
    lines.append("```")
    lines.append("")
    if b.credits.isrc_prefix:
        lines.append(f"*ISRC prefix:* `{b.credits.isrc_prefix}`")
        lines.append("")
    return "\n".join(lines)


def _parse_duration_to_seconds(duration: str | None) -> int:
    if not duration:
        return 0
    parts = duration.split(":")
    try:
        if len(parts) == 2:
            return int(parts[0]) * 60 + int(parts[1])
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    except ValueError:
        return 0
    return 0


def _seconds_to_clock(seconds: int) -> str:
    minutes, sec = divmod(seconds, 60)
    return f"{minutes:02d}:{sec:02d}:00"


def _render_credits(b: Booklet, cat: str) -> str:
    lines: list[str] = []
    lines.append(f"# {cat} — CREDITS AND MUSICIANS")
    lines.append("")
    lines.append("## CREDITS")
    lines.append("")
    lines.extend(_credits_lines(b))
    lines.append("")
    lines.append("## MUSICIANS")
    lines.append("")
    for a in b.artists:
        lines.append(f"- **{a.name.upper()}**, {a.instrument}")
    lines.append("")
    return "\n".join(lines)


def _credits_lines(b: Booklet) -> list[str]:
    c = b.credits
    rows = [
        ("Recording producer", c.recording_producer),
        ("Recording engineer", c.recording_engineer),
        ("Mastering (original)", c.mastering),
        ("Liner notes", c.liner_notes_author),
        ("English translation", c.english_translation),
        ("German translation", c.german_translation),
        ("Cover photo", c.cover_photo),
        ("Cover design", c.cover_design),
        ("Artist photos", c.artist_photos),
        ("Sponsor", c.sponsor),
        ("Cooperation", c.cooperation),
        ("ISRC prefix", c.isrc_prefix),
        ("EAN", c.ean),
        ("Previous catalog", c.previous_catalog),
        ("Release date", c.release_date),
        ("℗", c.p_line),
        ("©", c.c_line),
    ]
    return [f"- **{label}:** {value}" for label, value in rows if value]


def _render_bio(artist, cat: str) -> str:
    lines: list[str] = []
    lines.append(f"# {artist.name}, {artist.instrument}")
    lines.append("")
    lines.append(f"*Catalog reference: {cat}*")
    lines.append("")
    if artist.bio:
        lines.append(artist.bio.strip())
    else:
        lines.append("*[Bio missing — to be sourced / verified before publication.]*")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("> **Redaksjonsnote:** Bio må verifiseres mot dagens fakta før trykk.")
    lines.append("")
    return "\n".join(lines)
