# Designnotat — matriser og programmeringskonstruksjoner

Oppfølging av skannerapporten (`smath_vokabular.md`). «Quick wins»
(operatorer `≡ & |`, skalare funksjoner, flere enheter) er **implementert**
i `smath_writer.py`. Dette notatet gjelder resten — matriser og
programmeringskonstruksjoner — og skal godkjennes før implementering.

Notatet bygger på inspeksjon av hvordan SMath faktisk lagrer disse
konstruksjonene i korpuset (`sample-sm/SMath/`).

---

## Viktig: mye virker allerede

Etter quick wins kompilerer `smath_writer` **ethvert** `navn(arg, …)` til
et funksjonskall og teller argumentene selv. Det betyr at følgende
allerede fungerer som rå funksjonskall — ingen ny kode trengs:

| Konstruksjon | SMath-lagring (verifisert i korpuset) | Skriv i dag som |
|--------------|----------------------------------------|-----------------|
| Matrise | `celle1 … celleN  rader kolonner  mat`  (args = rader·kol + 2) | `mat(a, b, c, d, 2, 2)` |
| Elementoppslag | `M  i  j  el` | `el(M, i, j)` |
| Løser | `likning  variabel  solve` | `solve(A*x^2 + B*x + C, x)` |
| Tallsekvens | `start  slutt  range` | `range(1, n)` |
| Sum | `kropp  indeks  start  slutt  sum` | `sum(led(i), i, 1, n)` |

Det som **mangler** er (a) ergonomi — slippe å legge ut matriseceller for
hånd — og (b) ekte støtte for `for`-løkker, som ikke er et vanlig
funksjonskall.

---

## Forslag 1 — matrise-ergonomi (lav innsats, anbefalt)

Compileren lager riktig `mat`-kall, men brukeren må selv legge ut celler
radvis + rader + kolonner. Forslag: en hjelpemetode.

```python
ws.matrix("K", [[k11, k12],
                [k21, k22]])      # bygger  K := mat(k11,k12,k21,k22, 2,2)
```

`matrix(navn, rader)` tar en liste av lister, validerer at radene er like
lange, og setter sammen `mat`-kallet. Cellene kan være tall, variabelnavn
eller uttrykk (kjøres gjennom kompilatoren).

Elementoppslag `el(M, i, j)` trengs ingen egen metode — fungerer som
funksjonskall.

**Innsats:** liten. **Risiko:** liten. SMath-lagringen er verifisert.

## Forslag 2 — tynne hjelpere for solve / sum / range (valgfritt)

Disse virker som rå kall allerede. Hjelpere gir bare lesbarhet:

```python
ws.assign("x := solve(A*x^2 + B*x + C, x)")     # virker i dag
```

Anbefaling: **ikke** lag egne metoder nå — dokumentér heller mønsteret i
README. Mindre API å vedlikeholde.

## Forslag 3 — `for`-løkker (høy innsats, egen vurdering)

`for` i SMath er **ikke** et vanlig funksjonskall. Inspeksjon viser at
løkkekroppen er en sekvens av setninger med egne `:=`-tilordninger
(lokale variabler `f_val`, `f_prime`, …) — altså ekte iterativ
programmering, ikke et uttrykk.

For å støtte dette trengs:
- en måte å bygge en setningssekvens (`line(...)`) med flere `:=` inni,
- en `ws.for_loop(indeks, sekvens, kropp)`-metode,
- utvidet kompilator som tar imot fler-setnings-kropper.

**Vurdering:** `for`-løkker hører til iterativ programmering, ikke
statiske beregningsark. De fleste prosjekteringsark trenger dem ikke.
Anbefaling: **utelat inntil videre** — ta det som egen jobb hvis et
konkret ark krever det. `solve`/`sum` dekker de vanligste tilfellene
(likningsløsning, summering) uten løkker.

---

## Anbefalt beslutning

| Punkt | Anbefaling |
|-------|------------|
| Matrise-metode (`ws.matrix`) | **Implementer** — liten innsats, klart nyttig |
| Hjelpere for solve/sum/range | Dropp egne metoder — dokumentér mønsteret i README |
| `for`-løkker | Utelat nå — egen jobb ved konkret behov |

Gi tilbakemelding på om `ws.matrix` skal implementeres, så fullføres den.
`for`-løkker tas eventuelt som egen bestilling senere.
