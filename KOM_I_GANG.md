# Kom i gang med lawo-booklet

Denne instruksen er skrevet for deg som er helt fersk på dette. Du gjør **Del 1
nå på iPad** (5 min), **Del 2 senere på PC-en på jobben** (ca 15 min første
gang), og **Del 3 er bare én kommando per booklet** etterpå.

---

## Del 1 — Nå, på iPaden: Skaff API-nøkkel

### Hva er en API-nøkkel?

En API-nøkkel er som et passord, men for programmer i stedet for mennesker.
Programmet vårt skal snakke med Claude (AI-en fra Anthropic), og Anthropic må
vite at det er deg som ringer — slik at de kan fakturere deg for bruken.
Nøkkelen er en lang tegnstreng som ser slik ut:

```
sk-ant-api03-abc123XYZ.....veldigLangStrengmedTegn
```

Du oppretter den én gang, lagrer den trygt, og programmet bruker den hver gang
det kjører.

**Hva koster det?** Du betaler bare for det du bruker. Hver booklet vi sender
til Claude koster typisk **30 øre – 2 kroner** avhengig av størrelse.
Anthropic krever at du legger inn et betalingskort og setter et månedlig tak
(f.eks. 100 kr) så du ikke kan bli overrasket.

### Steg-for-steg på iPad

1. Åpne **Safari** og gå til **`console.anthropic.com`**
2. Trykk **Sign Up** (eller logg inn hvis du allerede har konto)
3. Bekreft e-postadressen via e-posten du får
4. Inne på dashboard: trykk **Plans & Billing** (eller **Settings → Billing**)
   og legg inn et betalingskort. Sett en månedlig budsjettgrense — f.eks.
   **$10** (ca 110 kr) er nok for mange dusin bookleter.
5. Trykk **API Keys** (i venstre meny)
6. Trykk knappen **Create Key**. Gi den et navn som f.eks. **`lawo-booklet`**
   så du vet hva den brukes til.
7. **VIKTIG:** Nøkkelen vises **bare én gang**. Kopier den nå og lim inn i
   Notater-appen din (eller en passordmanager). Når du lukker vinduet er den
   borte og du må lage en ny.
8. Den ser slik ut: `sk-ant-api03-...` (omtrent 100 tegn lang)

Når du har den lagret trygt, er Del 1 ferdig. Du kan gå videre når du er ved
PC-en.

---

## Del 2 — På PC-en på jobben: Engangsinstallasjon

Dette gjør du **én gang**. Etterpå er det bare én kommando per booklet.

### Steg 1: Installer Python

1. Gå til **`python.org/downloads`** i nettleseren
2. Trykk den store gule knappen **"Download Python 3.12.x"** (eller nyere)
3. Åpne nedlastet `.exe`-fil
4. **VIKTIG:** Kryss av boksen **"Add python.exe to PATH"** nederst i
   installasjonsvinduet før du trykker "Install Now"
5. La installasjonen fullføre, lukk vinduet

For å sjekke at det virket:

1. Trykk Windows-tasten, skriv **`PowerShell`**, åpne **Windows PowerShell**
2. Et svart vindu åpnes. Skriv inn:
   ```
   python --version
   ```
   Trykk Enter. Du skal se noe sånt som `Python 3.12.3`. Hvis du får "ikke
   gjenkjent som kommando", glemte du å krysse av PATH-boksen — kjør
   installasjonen på nytt.

### Steg 2: Last ned koden fra GitHub

1. Gå til
   `https://github.com/vegardlandaas/2diabetes-katalog/tree/claude/resume-chat-feature-2SQhJ`
   i nettleseren
2. Trykk den grønne **`< > Code`**-knappen
3. Velg **Download ZIP**
4. Pakk ut zip-fila til en mappe du finner igjen — f.eks.
   `C:\Users\DittNavn\Documents\lawo-booklet`

### Steg 3: Installer programmet

1. Åpne PowerShell igjen
2. Naviger til mappen der du pakket ut zip-fila. Skriv:
   ```
   cd C:\Users\DittNavn\Documents\lawo-booklet
   ```
   (Bytt ut stien med din faktiske sti.) Trykk Enter.

3. Skriv:
   ```
   pip install -e .
   ```
   Trykk Enter. **`pip`** er Pythons pakkeinstallatør. **`-e .`** betyr
   "installer pakken som ligger her i mappen, i editerbar modus".

   Det vil rulle masse tekst i et halvt minutt mens den laster ned biblioteker
   (anthropic, pymupdf, m.fl.). Når du ser ledeteksten `PS C:\...>` igjen er
   det ferdig.

4. Sjekk at det virket. Skriv:
   ```
   lawo-booklet --help
   ```
   Du skal se en help-tekst med alle flagg listet opp. Hvis du får "ikke
   gjenkjent", kontakt meg igjen.

### Steg 4: Lagre API-nøkkelen som miljøvariabel

En **miljøvariabel** er en innstilling som ligger i Windows og som programmer
kan lese. Du legger inn API-nøkkelen én gang, og programmet finner den
automatisk hver gang det kjører — du slipper å lime den inn på nytt.

#### Permanent (anbefalt)

1. Trykk Windows-tasten, skriv **`miljøvariabler`** (eller
   **`environment variables`**), trykk **Rediger miljøvariablene for din konto**
2. Trykk **Ny...** under "Brukervariabler"
3. **Variabelnavn:** `ANTHROPIC_API_KEY`
4. **Variabelverdi:** lim inn nøkkelen fra Notater (`sk-ant-api03-...`)
5. Trykk **OK**, **OK**, **OK**
6. **Lukk PowerShell og åpne et nytt vindu** — miljøvariabler oppdateres ikke
   i åpne vinduer.

For å sjekke at det virket, i nytt PowerShell-vindu:
```
echo $env:ANTHROPIC_API_KEY
```
Trykk Enter. Du skal se nøkkelen din skrevet ut. Hvis du ser ingenting, gå
tilbake og dobbeltsjekk variabelnavnet (uten mellomrom, store bokstaver,
understrek).

#### Midlertidig (bare for én sesjon)

Hvis du heller vil teste først uten å lagre permanent:
```
$env:ANTHROPIC_API_KEY = "sk-ant-api03-din-nøkkel-her"
```
Denne forsvinner når du lukker PowerShell.

### Steg 5: Konverter din første booklet

1. Legg en booklet-PDF (f.eks. `LWC1515.pdf`) i en mappe — la oss si
   **`C:\Users\DittNavn\Documents\bookleter`**
2. I PowerShell, skriv:
   ```
   lawo-booklet C:\Users\DittNavn\Documents\bookleter\LWC1515.pdf
   ```
3. Programmet vil skrive tre statuslinjer:
   ```
   [1/3] Extracting text from LWC1515.pdf...
   [2/3] Sending 23,847 chars to Claude (claude-opus-4-7)...
   [3/3] Rendering Markdown files to ...\LWC1515_manus...
   ```
4. Når det er ferdig, åpne mappen `LWC1515_manus` ved siden av PDF-en. Der
   ligger alle fem `.md`-filene:
   - `LWC1515 Booklet Manus v1.md`
   - `LWC1515 - Sporliste.md`
   - `LWC1515 - TOC.md`
   - `LWC1515 - Credits and Musicians.md`
   - `LWC1515_Bio_-_Marianne_Hirsti.md` (etc — én per artist)

5. Åpne `.md`-filene i hvilken som helst tekstredigerer (Notisblokk virker,
   men **VS Code** eller **Typora** gir penere visning). Du kan kopiere
   innholdet rett inn i Word om du vil.

---

## Del 3 — Daglig bruk

Hver gang du skal konvertere en ny booklet:

1. Åpne PowerShell (Windows-tasten → skriv `PowerShell`)
2. Skriv kommandoen (ett mellomrom mellom `lawo-booklet` og PDF-stien):
   ```
   lawo-booklet C:\sti\til\BOOKLET.pdf
   ```
3. Vent 20–60 sekunder. Ferdig.

### Nyttige varianter

```
# Oppgi katalognummer eksplisitt (hvis automatisk gjenkjenning ikke fungerer)
lawo-booklet --catalog LWC1515 C:\sti\LWC1515.pdf

# Velg en spesifikk output-mappe
lawo-booklet --output C:\manus\LWC1515 C:\sti\LWC1515.pdf

# Lagre råteksten Claude fikk se (for feilsøking)
lawo-booklet --dump-text raw.txt C:\sti\LWC1515.pdf

# Raskere/billigere modus (lavere kvalitet)
lawo-booklet --no-thinking C:\sti\LWC1515.pdf
```

---

## Hvis noe går galt

Lim inn feilmeldingen i chatten med meg, så feilsøker vi sammen. Vanlige
fallgruver:

- **"ANTHROPIC_API_KEY"-feil:** Du glemte å lukke og åpne nytt PowerShell-
  vindu etter at du la til miljøvariabelen.
- **"401 Authentication error":** Nøkkelen er feilstavet eller utløpt —
  sjekk console.anthropic.com.
- **"429 Rate limit":** Du har truffet månedstaket. Øk det i Billing-fanen.
- **OCR-feil på skannede PDF-er:** Du må installere Tesseract separat
  (`https://github.com/UB-Mannheim/tesseract/wiki` for Windows). Programmet
  jobber uten det, men bare for PDF-er som har ekte tekstlag (ikke ren skann).
