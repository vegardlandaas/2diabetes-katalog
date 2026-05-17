# lawo-booklet

Konverter ferdige LAWO Classics e-bookleter (PDF eller DOCX) til de fem LAWO-manusfilene som Markdown.

## Hva det produserer

For en input-fil produseres følgende `.md`-filer i en output-mappe:

1. `LWC#### Booklet Manus v1.md` — hovedmanus med EDITOR'S NOTE, TRACK LISTING, LINER NOTES, BIOS, CREDITS, INTERNT
2. `LWC#### - Sporliste.md` — sporliste på originalspråk for designer
3. `LWC#### - TOC.md` — CD-TOC i Pyramix-stil for fysisk produksjon
4. `LWC#### - Credits and Musicians.md` — caps-format for designer
5. `LWC####_Bio_-_[Artist].md` — én bio-fil per medvirkende artist

## Installasjon

Krever Python 3.10+ og en Anthropic API-nøkkel.

```bash
pip install -e .
```

For OCR-støtte på skannede PDF-er, installer Tesseract som systemavhengighet:

```bash
# Debian/Ubuntu
sudo apt install tesseract-ocr tesseract-ocr-nor tesseract-ocr-deu

# macOS
brew install tesseract tesseract-lang
```

Programmet fungerer uten Tesseract — det faller bare tilbake til ren PDF-tekstutpakking.

## Bruk

```bash
export ANTHROPIC_API_KEY=sk-ant-...

# Enkleste form — output havner i en mappe ved siden av inputfila
lawo-booklet path/to/LWC1515.pdf

# Spesifiser katalognummer eksplisitt og velg output-mappe
lawo-booklet --catalog LWC1515 --output ./manus ./skann/LWC1515.pdf

# Debug-modus: lagre rå tekst og parsed JSON
lawo-booklet --dump-text raw.txt --dump-json parsed.json LWC1515.pdf
```

### Flagg

| Flagg            | Forklaring                                                           |
| ---------------- | -------------------------------------------------------------------- |
| `--catalog`      | LWC####. Hvis utelatt, prøver Claude å detektere fra bookletteksten. |
| `--output`       | Output-mappe. Default: `<input>/<catalog>_manus/`                    |
| `--model`        | Claude-modell. Default `claude-opus-4-7`.                            |
| `--no-ocr`       | Slå av Tesseract-fallback for image-only PDF-sider.                  |
| `--no-thinking`  | Slå av adaptive thinking (raskere/billigere, lavere kvalitet).       |
| `--max-tokens`   | Max output-tokens for Claude-kallet. Default 16000.                  |
| `--dump-text`    | Skriv ekstrahert råtekst hit før Claude-kall (debug).                |
| `--dump-json`    | Skriv parsed Booklet-objekt som JSON hit (debug).                    |
| `--api-key`      | Override `$ANTHROPIC_API_KEY`.                                       |

## Arkitektur

```
lawo_booklet/
├── extract.py      # PDF (PyMuPDF) + DOCX (python-docx) + OCR fallback (Tesseract)
├── conventions.py  # LAWO-konvensjonene som et stabilt prompt-prefix
├── schema.py       # Pydantic-modeller for Booklet/Track/Artist/Credits/...
├── analyze.py      # Claude API: messages.parse() med structured output + prompt caching
├── render.py       # 5 Markdown-filtyper fra Booklet-objektet
└── cli.py          # argparse-CLI
```

`conventions.py` sendes som en `cache_control: ephemeral` system-blokk så
gjentatte kjøringer mot samme modell betaler ~0.1× input-kostnad for
konvensjonsblokken.

## Kjente begrensninger

- TOC genereres med tilgjengelig data — frame-presis tid og full ISRC-range
  må fortsatt verifiseres mot Pyramix/Excel.
- Bio-filer trenger fortsatt redaksjonell verifisering (alle 1993-bios er
  30+ år gamle).
- Cross-contamination-mønsteret (LWC1461 Hallayö) flagges men ikke
  korrigeres automatisk — manuell sjekk mot bakside er fortsatt påkrevd.
