# Hvordan jobbe videre når chatten er borte

Hver Claude Code-sesjon på web kjører i en midlertidig container som blir
gjenvunnet etter en periode med inaktivitet — så selve samtaleloggen vår er
borte neste gang du åpner Code. Men **alt arbeidet ligger trygt på GitHub** og
er tilgjengelig fra hvilken som helst ny sesjon eller direkte på github.com.

## Hva som forsvinner vs hva som består

| Forsvinner når sesjonen er borte | Består på GitHub |
|---|---|
| Selve samtaleloggen vår | All koden i `lawo_booklet/` |
| Min midlertidige container (de installerte pakkene her) | `KOM_I_GANG.md` med teskje-instruksen |
| Eventuelle filer jeg laget i `/tmp/` | `README.md`, `pyproject.toml` |
| Min hukommelse av hva vi diskuterte | LAWO-konvensjonene (`conventions.py`) |
| | `FORTSETTE_SENERE.md` (denne fila) |

## Hvordan starte en ny sesjon og fortsette

### Alternativ 1 — Du jobber bare på PC-en (vanligst)

Du trenger ikke Claude Code i det hele tatt. Når installasjonen i
`KOM_I_GANG.md` er gjort, kjører du bare `lawo-booklet <pdf>` fra PowerShell.
Programmet bruker Claude internt via API-nøkkelen din.

### Alternativ 2 — Du vil endre eller utvide programmet

1. Åpne Claude Code på web (`claude.ai/code`) eller i terminalen
2. Start ny sesjon på dette repoet (`vegardlandaas/2diabetes-katalog`)
3. Den nye Claude leser koden fra branchen, men kjenner ikke vår
   samtaleshistorikk
4. Gi en kort gjenoppfrisking, f.eks.:
   > *"Jeg bygger på lawo-booklet på branchen
   > `claude/resume-chat-feature-2SQhJ`. Les `KOM_I_GANG.md` og
   > `lawo_booklet/conventions.py` for kontekst. Jeg vil
   > [legge til X / fikse Y]."*
5. Den nye Claude kan da fortsette der vi slapp

## Praktiske tips for fremtidige sesjoner

- **Bookmark branchen på GitHub:**
  `github.com/vegardlandaas/2diabetes-katalog/tree/claude/resume-chat-feature-2SQhJ`
  — så finner du alltid filene
- **Hold deg på samme branch** når du fortsetter samme arbeid. Hvis du vil
  rydde, kan en fremtidig Claude-sesjon merge denne branchen inn i `main` for
  deg
- **Lagre LAWO-prosjektinstruksjonen din** (den lange teksten du limte inn
  først) i et eget dokument. Den definerer arbeidsstilen og kan brukes som
  "system prompt" hvis du senere går over til Anthropic Console direkte
- **For større endringer:** lim inn `KOM_I_GANG.md` eller relevante kodefiler
  i starten av neste sesjon så den nye Claude har konteksten med en gang

## Hva du IKKE trenger å bekymre deg for

- API-nøkkelen ligger i Windows-miljøvariablene på PC-en din — den kommer
  aldri til Claude Code eller GitHub
- Den månedlige takgrensen på `console.anthropic.com` beskytter deg uansett
  hva du gjør
- Hvis du gjør noe galt med koden, kan du alltid laste ned zip-fila på nytt
  fra GitHub og starte friskt

## Filer i prosjektet — hvor ting ligger

```
2diabetes-katalog/
├── README.md                  Kort prosjektbeskrivelse + bruksanvisning
├── KOM_I_GANG.md              Teskje-instruks for førstegangsoppsett
├── FORTSETTE_SENERE.md        Denne fila
├── pyproject.toml             Definerer hva som installeres med `pip install -e .`
└── lawo_booklet/              Selve programkoden
    ├── extract.py             Leser PDF/DOCX, OCR-fallback
    ├── conventions.py         LAWO-konvensjonene (sendes til Claude)
    ├── schema.py              Strukturen Claude returnerer (Booklet, Track, ...)
    ├── analyze.py             Selve Claude API-kallet
    ├── render.py              Genererer de 5 Markdown-filene
    └── cli.py                 Kommandolinje-grensesnittet
```
