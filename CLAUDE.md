# LAWO Classics — Booklet Manus Automatisering

## Prosjektbeskrivelse

Vi bygger et Python-verktøy som ekstraherer tekst fra booklet-PDF-er (trykkefiler eller digitale bookleter)
og leverer strukturert Markdown-manus i henhold til LAWO Classics sin konvensjon.
Eier: Vegard Landaas, CEO, LAWO Classics (lawo.no)

-----

## Filstruktur

```
/prosjekt
  CLAUDE.md                      ← denne filen
  booklet_til_markdown.py        ← hoved-script
  test_bookleter/                ← legg test-PDF-er her
  output/                        ← genererte .md-filer
```

-----

## Hoved-script: booklet_til_markdown.py

**Bruk:**

```bash
python booklet_til_markdown.py <sti-til-pdf> [lwc-nummer]
```

**Eksempel:**

```bash
python booklet_til_markdown.py test_bookleter/LWC1514_booklet.pdf LWC1514
```

**Output:** `LWC####_Booklet_Manus_v1.md`

**Avhengigheter:**

```bash
pip install pdfplumber
```

-----

## Output-struktur (LAWO-konvensjon)

Hvert Markdown-manus skal inneholde disse seksjonene i denne rekkefølgen:

1. `## EDITOR'S NOTE — VERIFICATION STATUS` — verifiseringssjekkliste, dato, kilder
2. `## TRACK LISTING` — komplett sporliste på originalspråk
3. `## LINER NOTES` — engelsk essaytekst med forfatter-credit
4. `## BIOS` — én bio per artist, på engelsk
5. `## CREDITS` — original innspilling + LAWO reissue-team
6. `## TEXTS` — sangtekster/libretto (hvis aktuelt)
7. `## TRANSLATIONS` — oversettelser (hvis aktuelt)
8. `## COLOPHON` — kolofon (hvis aktuelt)
9. `## INTERNT — IKKE FOR TRYKK` — alltid sist, skal slettes før PDF-eksport

-----

## LAWO-konvensjoner (KRITISK)

### Språkregler

- **Sportitler:** Kun originalspråk — aldri oversatt
  - Grieg = norsk (bokmål/nynorsk/dansk-influert, som i autografen)
  - Tysk Lieder = tysk
  - Halvorsen/Drachmann = dansk
  - Folkesanger = dialektstavemåte bevart
- **Liner notes og biografier:** Kun engelsk
- **Samtale med Vegard:** Norsk

### Stavemåter som ALLTID bevares

- Schjelderup-Ebbe (med bindestrek)
- Griegs autograf: "Min Tanke er et mægtigt Fjeld", "Den Bergtekne", "Tytebæret"
- Dialektvarianter: "Ifjor gjætt' eg geitinn", "Eg seer deg ut før gluggjin"
- "Den Bergtekne" — ikke "Bergtatt"

### Filnavn-konvensjon (LAWO standard)

```
LWC[nr]_[contenttype]_[language]_v[version].[ext]
LWC[nr]_[Artist]_[AlbumTitle]/
```

- Innholdstyper: booklet-tekst, pressetekst, kort-resyme, lang-resyme, metadata, sitater, streaming-beskrivelser, talking-points, salgsark, briefing
- Språkkoder: ISO 639-1 i uppercase (NO, EN, DE, FR, IT, JP)
- Hyphens mellom ord innen ett felt; underscore mellom felt

### De 5 leveransefilene per utgivelse

```
LWC####_Booklet_Manus_v1.md         ← dette scriptet lager grunnlaget
LWC#### - Sporliste.docx
LWC#### - TOC.docx
LWC#### - Credits and Musicians.docx
LWC####_Bio_-_[Fornavn]_[Etternavn].docx   ← én per artist
```

-----

## Standard LAWO Reissue-team 2025/2026

| Rolle               | Person                            |
|---------------------|-----------------------------------|
| Digitization        | Vegard Landaas                    |
| Balance engineering | Morten Lindberg                   |
| Editing             | Morten Lindberg                   |
| Mastering           | Thomas Wolden                     |
| Booklet editor      | Torgeir Landaas                   |
| Cover design        | Anna Julia Granberg / Blunderbuss |
| ℗/©                 | LAWO under licence from CREO      |

**Unntak:** LWC1461 (Hallayö) bruker Audun Strype som balance engineer.

-----

## Kjente feilmønstre å sjekke

### Excel (ISRC_og_EAN_tildeling.xlsx)

- `# of Total Tracks` inneholder ofte feilverdier (655, 656, 657) — korriger til faktisk antall
- `ISRC No.` har ofte kun prefiks (eks. `NOEHX2655`) — full range må genereres
- Felt 28–30 (reissue-team) er ofte tomme

### Pyramix

- ISRC-duplikater fra Victoria 1993 (NOGVA-numre) — ignorer, bruk LAWO-ISRC
- Songwriter-attribusjon kan være feil
- Tempo-typografier: "ildfudlt" → "ildfuldt", "on fuoco" → "con fuoco"
- Verktitler kan stå på feil språk

### Cross-contamination (LWC1461-advarsel)

Sjekk alltid at PDF-bakside og Excel-TOC refererer til samme utgivelse.
Diskrepans i TT er rødt flagg.

-----

## Etablerte utgivelser og status

### Grieg piano-serien (Braaten piano, Schjelderup-Ebbe liner notes)

| Katalog      | Vol  | Status        |
|--------------|------|---------------|
| LWC1449      | 1    | Mangler skann |
| LWC1450–1460 | 2–12 | ✓             |

Schjelderup-Ebbe-rettigheter: **AVKLART** for hele piano-serien.

### Grieg Songs-serien

| Katalog | Vol | Artister                                   | Spor | TT       |
|---------|-----|--------------------------------------------|------|----------|
| LWC1513 | I   | Skram + Jansen                             | —    | ✓ ferdig |
| LWC1514 | II  | Skram + Jansen                             | 23   | 59:07    |
| LWC1515 | III | Hirsti + Jansen (+Skram)                   | 26   | 76:05    |
| LWC1516 | IV  | Hirsti + Pfeiler + Sandve + Skram + Jansen | 27   | 62:41    |

Nils Grinde-rettigheter (liner notes Vol. II–IV): **Verifiseres** via bo eller forlag.

### Harpe / Ballett

| Katalog | Tittel                   | Status                  |
|---------|--------------------------|-------------------------|
| LWC1481 | The Golden Harp          | ✓                       |
| LWC1448 | Great Works for the Harp | ✓                       |
| LWC1461 | Hallayö – Frost Night    | ⚠️ Excel-TOC kontaminert |

-----

## Master-biografier (bruk som utgangspunkt)

### Geir Henning Braaten, piano

Norwegian pianist Geir Henning Braaten (b. 1944, Odalen) is one of his country's most active and significant pianists. He studied at the Oslo Conservatory of Music with Magne Elvestrand, Nicolai Dirdal, and Robert Riefling, making his debut in 1966. He continued his studies for six years in Paris with Yvonne Lefébure, in Vienna with Bruno Seidlhofer, and in Spain.
In 1967 Braaten won first prize in the Princess Astrid Competition for young Norwegian pianists. He won first medal in the Concurso Maria Canals in Barcelona (1972), and was a prizewinner in the Concours Debussy in Saint-Germain-en-Laye (1977). He has appeared regularly as soloist with all the major Norwegian symphony orchestras, performed many times on Norwegian radio and television, and toured extensively in Europe, the United States, the Middle East, and across Asia, including Japan, Korea, Taiwan, and Hong Kong, with further engagements in Australia, Brazil, Mexico, the Seychelles, and several African countries. During the 1991 Mozart bicentennial year he performed all 30 Mozart piano concertos with a Norwegian chamber orchestra.
His discography is extensive. The cornerstone is the complete edition of Grieg's piano music on twelve discs for Victoria — a project that received the MIDEM Award for "Best Special Edition" at Cannes in January 1995, and gave rise to anniversary concerts including a performance with the Royal Philharmonic Orchestra on the 150th anniversary of Grieg's birth.
Braaten has collaborated with conductors including Moshe Atzmon, Aldo Ceccato, Mariss Jansons, Maurizio Kagel, Ken-Ichiro Kobayashi, Tadaaki Otaka, Arturo Tamayo, Walter Weller, and Sir David Willcocks. He had a long collaboration with violinist Aaron Rosand, and continues active chamber-music partnerships, including ongoing work with violinist Ole Bohn. Long associated with the Norwegian Academy of Music as associate professor (from 1990), he is now retired from his teaching post but continues a busy concert schedule. He is a keen supporter of contemporary Norwegian music, and a number of Norwegian composers have written works especially for him.

### Knut Skram, baritone

Norwegian baritone Knut Skram (b. 1937) also has a degree in architecture. He studied in the USA, in Germany, and in Italy. He made his debut at the Norwegian Opera in Oslo in 1964. Since then he has sung more than 50 leading roles with that company, among these the title roles in Jevgenij Onegin, Don Giovanni, Der fliegende Holländer and Simon Boccanegra.
In 1967 he won 1st prize in the Munich International Competition, and 4 years later 1st prize in Helsinki. Mr Skram has been a frequent guest with the Glyndebourne Festival Opera, Aix-en-Provence Festival, the Spoleto Festival both in the USA and in Italy, and other international Festivals. Knut Skram has been engaged by many leading opera companies including those in Berlin (Staatsoper and Deutsche Oper), Munich, Firenze, Buenos Aires, Brussels and Paris. He has sung "Scarpia" at the Bolsjoj Theatre in Moscow and at the Arena di Verona. In April 1992 he made his debut as "Hans Sachs" at the Opera de Nice.
An outstanding interpreter of lieder, Mr Skram has made 9 recordings and given recitals in Hamburg, Munich, Philadelphia, New York and all the Scandinavian capitals. He has appeared in more than a dozen TV-productions of operas, some of which are available on video (notably "Le nozze di Figaro" with Kiri te Kanawa). Knut Skram has appeared with all the leading Scandinavian orchestras. He has also been a soloist with Wiener Symfoniker, London Philharmonic Orchestra (Promenade Concert in Albert Hall), Orchestre National de France and Orchestra di Santa Cecilia in Rome. In 1982 Knut Skram received the critics' prize for the title role in "Don Juan" and was made a knight of the St. Olav's order for his work as an opera singer.

### Marianne Hirsti, soprano

Marianne Hirsti is one of Norway's most prominent singers. She has sung major parts at opera houses in Hamburg, Cologne and Stuttgart, appeared at international festivals (opera and recitals) such as Edinburgh, Ludwigsburg and Bergen, and she has recorded for labels such as Decca, Nimbus, EMI and Victoria. As recitalist she works regularly with the pianist Rudolf Jansen, with whom she has given recitals in many Norwegian cities, as well as in Copenhagen, Paris and London. In the summer of 1992 they gave two recitals at the Kuhmo Festival in Finland.
Hirsti has sung Pamina in "Die Zauberflöte" and Adele in "Die Fledermaus" at Den Norske Opera, and has performed under the Festspillene i Bergen, among other major appearances. In the winter of 1993 she was engaged for a concert tour of Japan and Hong Kong with the Oslo Philharmonic Orchestra under Mariss Jansons.

### Christa Pfeiler, mezzo-soprano

The mezzo-soprano Christa Pfeiler was born in Germany and studied voice and piano at the Conservatory of Music in Berlin with Elisabeth Freitag. She continued her vocal studies with Erna Spoorenberg at the Sweelinck Conservatory in Amsterdam, and received a soloist degree in 1982. She studied lieder interpretation with Elisabeth Schwarzkopf in Bern, Switzerland.
From 1983 to 1986 she was engaged by the Opera Studio of The Netherlands Opera Company in Amsterdam. She has appeared in concerts and recitals throughout Europe with conductors such as Edo de Waart, Lev Markiz, Kenneth Montgomery and Kees Bakels. With her husband, pianist Rudolf Jansen, she performs in recital. Christa Pfeiler was prize-winner at the International Vocal Competition in s'Hertogenbosch (The Netherlands), and at the International Opera and Belcanto Competition in Gent (Belgium).

### Rudolf Jansen, piano

Rudolf Jansen was born in Arnhem in the Netherlands. He completed his studies at the Amsterdam Music Conservatory in 1966, and was awarded the reputed Prix d'Excellence. He is teaching at the same Music Conservatory. Rudolf Jansen is renowned in the art of accompaniment, and has appeared throughout the world with many distinguished artists such as Elly Ameling, Peter Schreier, Dietrich Fischer-Dieskau, Birgit Finnilä, Tom Krause, Robert Holl, Andreas Schmidt, Hans Peter Blochwitz, Jean-Pierre Rampal, Irina Arkhipova and Olaf Bär. Rudolf Jansen has made several chamber music recordings, and is much in demand for his master classes.
*Note: Pfeiler og Jansen er gift — interessant PR-detalj for LWC1516.*

### Kjell Magnus Sandve, tenor

Kjell Magnus Sandve was born at Karmøy on the west coast of Norway. He has his music education from the Norwegian State Academy of Music and the State Opera School. His first engagement was at the Deutsches Nationaltheater in Weimar, where his repertoire included Tamino in "Die Zauberflöte". He had regular offers from the Norwegian National Opera and here he made his debut with Tamino in 1983 and Alfredo in "La Traviata" in 1984. He premiered the leading part of Osvald in Bibalo's opera "Ghosts" — after Ibsen's play. In 1985 he won the Sir Geraint Evans Mozart Prize at the "BBC Singer of the World" competition in Cardiff. Kjell Magnus Sandve's Tamino, Don Ottavio in Don Giovanni and Ferrando in "Così fan tutte" have brought him to the international scene. He has performed at Staatsoper Berlin, Staatsoper München, Oper der Stadt Köln, Arena di Verona and Wiener Staatsoper.

### Willy Postma, harp

Willy Postma studied in Rotterdam, Paris and New York. She began her career at the Rotterdam Philharmonic Orchestra (1963) and was engaged as solo harpist with the Trondheim Symphony Orchestra (from 1964). She then served as solo harpist with the Gothenburg Symphony Orchestra for a period from 1972. Postma has won international acclaim for her harp playing, and is much in demand as a soloist both in Norway and abroad. She started Northern Europe's first harp class at the Trondheim Municipal School of Music, and from 1991 served as harp pedagogue at the Norwegian Academy of Music. Since 1992 she has also been a guest professor at the Sibelius Academy in Helsinki.

-----

## Originalt produksjonsteam (Victoria 1993–1997)

| Rolle                 | Person                             | Utgivelser                       |
|-----------------------|------------------------------------|----------------------------------|
| Recording producer    | Arne-Peter Rognan                  | Hele Grieg Edition + Songs       |
| Recording engineer    | Morten Lindberg                    | Grieg piano + Songs Vol. III, IV |
| Recording engineer    | Ulrik Bugge                        | Songs Vol. II, IV                |
| Engineer (Feidje)     | Audun Strype                       | Hallayö                          |
| Mastering             | BEL Digital, Rognan + Lindberg     | Grieg Edition                    |
| Mastering (Postma)    | EURO Master AS, Rognan             | LWC1448                          |
| Booklet notes (piano) | Dag Schjelderup-Ebbe               | LWC1449–1460                     |
| Booklet notes (Songs) | Nils Grinde (1932–2013)            | LWC1514, 1515, 1516              |
| English translation   | Hal Sutcliffe                      | Songs Vol. III, IV               |
| German translation    | Hinrich Thedens                    | Songs Vol. IV                    |
| Cover design          | Petter Skau Jakobsen / StorMdesign | Grieg Edition                    |
| Photo of Braaten      | Morten Krogvold                    | Grieg piano-serien               |

-----

## Neste utviklingssteg (prioritert)

1. **Test på ekte PDF** — kjør scriptet på en booklet og evaluer output-kvalitet
2. **Excel-integrasjon** — hent ISRC/EAN/credits automatisk fra ISRC_og_EAN_tildeling.xlsx
3. **Nettlesergrensesnitt** — enkel drag-and-drop web-app (HTML/Python Flask)
4. **DOCX-eksport** — generer de 5 leveransefilene direkte fra Markdown
5. **Skjema-automatisering** — automatisk utfylling av distribusjonsportaler

-----

## Kontakt og referanser

- **CEO:** Vegard Landaas, LAWO Classics
- **Nettsted:** lawo.no
- **Komponist Feidje (LWC1461):** afeidje@me.com
