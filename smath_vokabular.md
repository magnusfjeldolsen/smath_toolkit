# SMath-vokabular — skannerapport

Kilde: `sample-sm\SMath`  
Skannet **89 .sm-filer**, 3588 regioner.

## Element-typer

| Type | Antall |
|------|-------:|
| `operand` | 14580 |
| `operator` | 8992 |
| `function` | 830 |
| `bracket` | 469 |

## Operatorer

| Operator | Args | Antall | Status | Betydning |
|----------|-----:|-------:|--------|-----------|
| `*` | 2 | 3334 | støttet | multiplikasjon |
| `:` | 2 | 2426 | støttet | tilordning  (navn := verdi) |
| `/` | 2 | 1240 | støttet | divisjon |
| `^` | 2 | 788 | støttet | potens |
| `-` | 2 | 503 | støttet | subtraksjon / unaer minus |
| `+` | 2 | 456 | støttet | addisjon |
| `-` | 1 | 100 | støttet | subtraksjon / unaer minus |
| `≤` | 2 | 57 | støttet | mindre eller lik |
| `≥` | 2 | 23 | støttet | stoerre eller lik |
| `≡` | 2 | 19 | **MANGLER** | likning / systemdefinisjon |
| `&` | 2 | 18 | **MANGLER** | logisk OG |
| `>` | 2 | 18 | støttet | stoerre enn |
| `<` | 2 | 8 | støttet | mindre enn |
| `|` | 2 | 2 | **MANGLER** | logisk ELLER |

## Funksjoner

Totalt **56** ulike funksjonsnavn.

### Støttet i smath_writer i dag

| Funksjon | Args | Antall |
|----------|------|-------:|
| `abs` | 1 | 6 |
| `cos` | 1 | 20 |
| `exp` | 1 | 6 |
| `if` | 3 | 94 |
| `ln` | 1 | 9 |
| `max` | 1 | 32 |
| `min` | 1 | 57 |
| `sin` | 1 | 54 |
| `sqrt` | 1 | 106 |
| `tan` | 1 | 35 |

### SMath innebygd — IKKE i smath_writer ennå

Dette er den prioriterte utvidelseslista.

| Funksjon | Args | Antall |
|----------|------|-------:|
| `Ones` | 2 | 1 |
| `T` | 1 | 2 |
| `acos` | 1 | 2 |
| `acot` | 1 | 20 |
| `asin` | 1 | 1 |
| `atan` | 1 | 11 |
| `ceiling` | 1 | 3 |
| `cols` | 1 | 3 |
| `cot` | 1 | 41 |
| `el` | 2, 3 | 31 |
| `eval` | 1 | 17 |
| `for` | 3, 4 | 7 |
| `length` | 1 | 10 |
| `line` | 4, 5, 6 | 10 |
| `mat` | 4, 5, 12, 6, 8, 10 | 95 |
| `matrix` | 2 | 3 |
| `range` | 2, 3 | 9 |
| `round` | 2, 1 | 8 |
| `rows` | 1 | 6 |
| `sign` | 1 | 1 |
| `solve` | 2 | 2 |
| `sum` | 4 | 4 |
| `vectorize` | 1 | 3 |
| `vlookup` | 3 | 4 |

### Brukerdefinerte funksjoner (definert i arkene)

Funksjoner på formen `f(x) := ...` funnet i korpuset — ikke API-relevant.

`M.c`, `M.res`, `M.s`, `N.c`, `N.res`, `N.s`, `dN.res`, `externalcompressionelement`, `f`, `internalbendingelement`, `internalcompressionelement`, `n_passes`, `p.0`, `µ.1`, `α.2`, `ε`, `ε.0.sol`, `σ`, `σ.c`, `σ.cI`, `σ.s`, `σ.x`

## Operand-styles

- `unit` — 2317
- `string` — 74

## Enheter funnet

Kan brukes til å utvide `UNITS` i smath_writer.

`mm`, `m`, `MPa`, `kN`, `deg`, `GPa`, `kPa`, `kg`, `s`, `N`, `K`, `W`, `%`, `Pa`, `Hz`, `‰`, `°C`, `J`, `g.e`, `e`, `kJ`, `cm`, `rad`, `day`

## Utvidelsesliste for smath_writer

**Operatorer som mangler:**

- `≡` (args=2, 19×) — likning / systemdefinisjon
- `&` (args=2, 18×) — logisk OG
- `|` (args=2, 2×) — logisk ELLER

**Innebygde funksjoner som mangler** (24 stk):

`Ones`, `T`, `acos`, `acot`, `asin`, `atan`, `ceiling`, `cols`, `cot`, `el`, `eval`, `for`, `length`, `line`, `mat`, `matrix`, `range`, `round`, `rows`, `sign`, `solve`, `sum`, `vectorize`, `vlookup`

**Merknader:**

- `mat` er matrisekonstruktøren — antall argumenter = rader·kolonner + 2.
- `el` er elementoppslag i matrise/vektor (2–3 argumenter).
- `min`/`max` brukes ofte med ett argument (en matrise/vektor).
- `for`, `sum`, `solve`, `range`, `line` er struktur-/programmeringsfunksjoner og krever egne byggemetoder, ikke bare et nytt funksjonsnavn.