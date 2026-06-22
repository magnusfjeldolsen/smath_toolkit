# smath-toolkit

Python-verktøy for å **generere**, **lese** og **mate** SMath Studio-regneark
(`.sm`) programmatisk — og for å hente formelgrunnlag ut av PDF-er til
markdown.

Utviklet i forbindelse med rammekriterium-beregninger for spissbærende peler
(Peleveiledningen 2019), men modulene er generelle.

---

## Innhold

| Modul | Hva det gjør |
|-------|--------------|
| `smath_writer.py` | Bygger `.sm`-filer fra vanlig matematisk notasjon. Infiks→RPN-kompilator + `Worksheet`-klasse med automatisk layout. |
| `smath_reader.py` | Leser `.sm`-filer og gjør RPN-feltene om til lesbare formler. |
| `pdf_to_markdown.py` | Trekker ut tekst fra PDF til strukturert markdown med tallnummererte overskrifter. |
| `smath_scan.py` | Skanner en mappe med `.sm`-filer og kartlegger alle operatorer, funksjoner og enheter — grunnlag for å utvide skriveren. |
| `eksempel/` | Fullt fungerende eksempel som bygger et rammekriterium-ark. |

## Krav

- Python 3.9+
- `pdf_to_markdown.py` krever PyMuPDF: `pip install pymupdf`
- `smath_writer.py` og `smath_reader.py` bruker kun Pythons standardbibliotek.

---

## Hurtigstart

```python
from smath_writer import Worksheet

ws = Worksheet(tittel="Bjelketverrsnitt")
ws.heading("INPUT")
ws.assign("b := 300 * mm",  unit="mm",  comment="Bredde")
ws.assign("h := 500 * mm",  unit="mm",  comment="Høyde")
ws.heading("BEREGNING")
ws.assign("W := b * h ^ 2 / 6", comment="Elastisk motstandsmoment")
ws.show("W", comment="Resultat")
ws.check("Sjekk", "W > 1.0e7 * mm ^ 3",
         naar_sann="OK", naar_usann="FOR LITEN")
ws.save("bjelke.sm")
```

Åpne `bjelke.sm` i SMath Studio — SMath regner ut alle feltene ved åpning.

Les en eksisterende fil:

```python
from smath_reader import formler
for f in formler("bjelke.sm"):
    print(f)
```

PDF → markdown (kommandolinje):

```
python pdf_to_markdown.py rapport.pdf
python pdf_to_markdown.py rapport.pdf --kapittel 4 -o kap4.md
```

---

## API — `Worksheet`

| Metode | Beskrivelse |
|--------|-------------|
| `Worksheet(tittel=None, units=None, ppi=96, auto_eval=True, gap=14)` | Nytt regneark. `units` overstyrer enhetslista. `auto_eval` evaluerer alle beregnede verdier. `gap` er loddrett luft etter hver region. |
| `.heading(tekst)` | Seksjonsoverskrift. |
| `.text(tekst, bold=False)` | Fritt tekstfelt. |
| `.assign("navn := uttrykk", unit=None, comment=None, evaluate=None)` | Beregningslinje. `unit` styrer visningsenhet. `evaluate` (standard `auto_eval`) viser `navn = verdi` på egen linje under. |
| `.show("navn", comment=None)` | Viser verdien til en variabel (`navn = verdi`). |
| `.check("navn", "betingelse", naar_sann, naar_usann, comment=None, evaluate=None)` | `if`-sjekk som gir en tekst; `evaluate` viser også verdien under. |
| `.matrix("navn", [[…], […]], comment=None, evaluate=None)` | Matrise/vektor fra en liste av lister (fylles radvis). |
| `.spacer(h=20)` | Loddrett luft. |
| `.save("sti.sm")` | Skriver `.sm`-fila. |

Alle metoder unntatt `save` returnerer `self`, så de kan kjedes.

Feltene plasseres automatisk nedover i kallrekkefølge. Siden SMath regner
**ovenfra og ned**, må en variabel defineres før den brukes — med dette
API-et skjer det naturlig fordi du skriver linjene i rekkefølge.

## Uttrykkssyntaks

| Kategori | Støttes |
|----------|---------|
| Operatorer | `+ - * / ^`, sammenligning `< > <= >=`, logikk `&` `\|`, likning `==` (lagres som `≡`) |
| Unær minus | `-x` |
| Funksjoner | `navn(arg, …)` for **ethvert** navn — innebygd eller brukerdefinert. Antall argumenter telles automatisk (komma-separert), så variabel aritet virker (`round(x)`, `round(x, 2)`). `max`/`min` med flere argumenter bygges om til maks/min over en kolonnevektor: `max(a, b, c)` → `max(mat(a,b,c,3,1))`. `max(M)` (én matrise) står urørt. |
| Enheter | tokens i `UNITS` (`m mm MPa GPa kN kg deg rad K W Hz day` …) — utvid med `Worksheet(units=...)` |
| Strenger | `"tekst i doble anførselstegn"` |
| Tilordning | `navn := uttrykk` |

> Matriser (`mat`, `el`), løser (`solve`), summer (`sum`) og `range` kan
> kalles direkte som funksjoner. Egne ergonomiske byggemetoder og
> `for`-løkker er beskrevet i `UTVIDELSE - matriser og programmering.md`.

Variabelnavn kan inneholde punktum (subskript i SMath: `f.yd` vises som *f*<sub>yd</sub>)
og greske bokstaver (`σ`, `γ`, `ε` …).

## API — `smath_reader`

| Funksjon | Beskrivelse |
|----------|-------------|
| `les_regioner("fil.sm")` | Liste av `(top, left, kind, innhold)`; `kind` = `"MATH"`/`"TEXT"`. |
| `formler("fil.sm")` | Bare matematikkfeltene som lesbare strenger. |

## API — `pdf_to_markdown`

| Funksjon | Beskrivelse |
|----------|-------------|
| `pdf_til_markdown("fil.pdf", "ut.md")` | Hele PDF-en til markdown. |
| `hent_kapittel("fil.pdf", 4, "ut.md")` | Ett toppkapittel (krever innholdsfortegnelse i PDF-en). |

## API — `smath_scan`

Kartlegger SMath-"vokabularet" i et korpus av `.sm`-filer, og merker hva
`smath_writer` allerede støtter og hva som mangler. Bruk rapporten som
utgangspunkt når skriveren skal utvides.

| Funksjon | Beskrivelse |
|----------|-------------|
| `skann("mappe")` | Returnerer en dict med statistikk (operatorer, funksjoner, enheter …). |
| `skriv_rapport(data, "ut.md")` | Skriver en markdown-rapport fra `skann()`-resultatet. |

```
python smath_scan.py sti/til/sm-filer -o smath_vokabular.md
```

---

## Forbehold — les før publisering

- **SMath-formatet er reversutviklet** fra SMath Studio 1.3.0.9126. Det er
  ikke en offisiell spesifikasjon. Genererte filer bør testes i den
  SMath-versjonen som faktisk brukes.
- Genererte filer valideres som velformet XML og kan leses tilbake med
  `smath_reader`, men **at fila åpner og regner korrekt i SMath må
  bekreftes manuelt** — verktøyet kan ikke kjøre SMath.
- `smath_writer` gjør **ingen enhets- eller dimensjonskontroll** — det er
  SMath som regner ut enhetene. Verktøyet bygger kun uttrykket.
- Uttrykksspråket er et **utvalg** av SMaths muligheter (se tabellen over).
  Matriser, integraler, summer o.l. støttes ikke av skriveren.
- I PDF-er er formler ofte **bilder** og fanges ikke av tekstlaget.
  `pdf_to_markdown` henter ut tekst og overskrifter, ikke formelgrafikk.
- Overskriftsgjenkjenning forutsetter **tallnummererte** overskrifter, og
  blir mest pålitelig når PDF-en har en innebygd innholdsfortegnelse.

## Filstruktur

```
smath-toolkit/
├── README.md
├── smath_writer.py        ← bygg .sm
├── smath_reader.py        ← les .sm
├── pdf_to_markdown.py     ← PDF → markdown
├── smath_scan.py          ← kartlegg SMath-vokabular i et korpus
├── smath_vokabular.md     ← skannerapport (generert fra et lokalt korpus)
├── UTVIDELSE - matriser og programmering.md   ← designnotat for videre arbeid
└── eksempel/
    ├── lag_rammekriterium.py     ← demo som bruker API-et
    ├── demo_alle_metoder.py      ← demo av alle metodene
    ├── Rammekriterium Fjell.sm   ← generert resultat
    └── Demo - alle metoder.sm    ← generert resultat
```

> `smath_scan.py` tar en mappe som argument. Korpuset rapporten er laget fra
> (`sample-sm/`) er **ikke** med i repoet — pek skanneren på dine egne `.sm`-filer.

## Lisens / bruk

Internt verktøy. Står fritt til å brukes og endres i organisasjonen.
