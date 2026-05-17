#!/usr/bin/env python3
"""booklet_til_markdown.py — Ekstraherer tekst fra LAWO booklet-PDF og
genererer et LAWO-konformt Markdown-manus som utgangspunkt for redaktøren.

Bruk:
    python booklet_til_markdown.py <sti-til-pdf> [lwc-nummer]

Output legges i ./output/LWC####_Booklet_Manus_v1.md
"""

from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

import pdfplumber


LAWO_REISSUE_TEAM_2025 = """\
| Rolle               | Person                            |
|---------------------|-----------------------------------|
| Digitization        | Vegard Landaas                    |
| Balance engineering | Morten Lindberg                   |
| Editing             | Morten Lindberg                   |
| Mastering           | Thomas Wolden                     |
| Booklet editor      | Torgeir Landaas                   |
| Cover design        | Anna Julia Granberg / Blunderbuss |
| ℗/©                 | LAWO under licence from CREO      |
"""

# Unntak fra standard reissue-team
REISSUE_TEAM_UNNTAK = {
    "LWC1461": "Audun Strype som balance engineer (ikke Morten Lindberg)",
}


def extract_pages(pdf_path: Path) -> list[str]:
    pages: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    return pages


def guess_lwc_number(filename: str) -> str | None:
    match = re.search(r"LWC\d{4}", filename, re.IGNORECASE)
    return match.group(0).upper() if match else None


def build_markdown(lwc: str, pdf_path: Path, pages: list[str]) -> str:
    today = date.today().isoformat()
    unntak = REISSUE_TEAM_UNNTAK.get(lwc)

    lines: list[str] = []
    lines.append(f"# {lwc} — Booklet Manus v1")
    lines.append("")

    lines.append("## EDITOR'S NOTE — VERIFICATION STATUS")
    lines.append("")
    lines.append(f"- **Dato:** {today}")
    lines.append(f"- **Katalog:** {lwc}")
    lines.append(f"- **Kilde-PDF:** `{pdf_path.name}`")
    lines.append(f"- **Antall sider ekstrahert:** {len(pages)}")
    lines.append("")
    lines.append("**Sjekkliste:**")
    lines.append("")
    lines.append("- [ ] Sportitler verifisert mot originalspråk (ingen oversettelser)")
    lines.append("- [ ] Stavemåter sjekket (Schjelderup-Ebbe, dialekttitler, Griegs autograf)")
    lines.append("- [ ] Liner notes på engelsk, med credit til forfatter")
    lines.append("- [ ] Biografier på engelsk, oppdatert mot master-bios i CLAUDE.md")
    lines.append("- [ ] Credits inkluderer originalt produksjonsteam + LAWO reissue-team 2025/2026")
    lines.append("- [ ] ISRC og EAN sjekket mot `ISRC_og_EAN_tildeling.xlsx`")
    lines.append("- [ ] PDF-bakside og Excel-TOC referer til samme utgivelse (cross-contamination-sjekk)")
    lines.append("- [ ] TT (total tid) krysssjekket mellom Pyramix, Excel og booklet")
    lines.append("- [ ] Tempo-typografier sjekket (`ildfudlt` → `ildfuldt`, `on fuoco` → `con fuoco`)")
    if unntak:
        lines.append("")
        lines.append(f"⚠️ **Unntak for {lwc}:** {unntak}")
    lines.append("")

    lines.append("## TRACK LISTING")
    lines.append("")
    lines.append("_Originalspråk bevares — aldri oversatt. Hent fra Excel TOC og kryssjekk mot Pyramix._")
    lines.append("")
    lines.append("```")
    lines.append("# Fyll inn sporliste her")
    lines.append("```")
    lines.append("")

    lines.append("## LINER NOTES")
    lines.append("")
    lines.append("_Engelsk essay. Krediter forfatter (Schjelderup-Ebbe / Grinde / annen)._")
    lines.append("")

    lines.append("## BIOS")
    lines.append("")
    lines.append("_Én bio per artist, på engelsk. Bruk master-biografiene i `CLAUDE.md` som utgangspunkt._")
    lines.append("")

    lines.append("## CREDITS")
    lines.append("")
    lines.append("### Original innspilling")
    lines.append("")
    lines.append("_Hent fra original booklet (Victoria 1993–1997). Se tabell i `CLAUDE.md`._")
    lines.append("")
    lines.append("### LAWO reissue-team 2025/2026")
    lines.append("")
    lines.append(LAWO_REISSUE_TEAM_2025)

    lines.append("## TEXTS")
    lines.append("")
    lines.append("_Sangtekster/libretto på originalspråk — hvis aktuelt._")
    lines.append("")

    lines.append("## TRANSLATIONS")
    lines.append("")
    lines.append("_Oversettelser — hvis aktuelt._")
    lines.append("")

    lines.append("## COLOPHON")
    lines.append("")
    lines.append("_Kolofon — hvis aktuelt._")
    lines.append("")

    lines.append("## INTERNT — IKKE FOR TRYKK")
    lines.append("")
    lines.append("**Skal slettes før PDF-eksport.**")
    lines.append("")
    lines.append("### Råtekst ekstrahert per side")
    lines.append("")
    for i, page_text in enumerate(pages, 1):
        lines.append(f"#### Side {i}")
        lines.append("")
        lines.append("```")
        lines.append(page_text.strip() if page_text.strip() else "(tom side)")
        lines.append("```")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(
            "Bruk: python booklet_til_markdown.py <sti-til-pdf> [lwc-nummer]",
            file=sys.stderr,
        )
        return 2

    pdf_path = Path(args[0])
    if not pdf_path.exists():
        print(f"Finner ikke PDF: {pdf_path}", file=sys.stderr)
        return 1

    lwc = args[1].upper() if len(args) > 1 else guess_lwc_number(pdf_path.name)
    if not lwc:
        print(
            "Klarte ikke å gjette LWC-nummer fra filnavn — oppgi det som andre argument.",
            file=sys.stderr,
        )
        return 1

    pages = extract_pages(pdf_path)
    markdown = build_markdown(lwc, pdf_path, pages)

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / f"{lwc}_Booklet_Manus_v1.md"
    output_path.write_text(markdown, encoding="utf-8")

    print(f"Skrev {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
