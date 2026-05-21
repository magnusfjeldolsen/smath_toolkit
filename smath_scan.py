# -*- coding: utf-8 -*-
"""
smath_scan  -  skanner en mappe med SMath-filer (.sm) og kartlegger alle
operasjoner, operatorer, funksjoner og enheter som brukes.

Hensikt: gi et fullstendig bilde av SMath-"vokabularet" i et korpus, slik
at smath_writer-API-et kan utvides systematisk. Rapporten merker hva
smath_writer allerede stoetter og hva som mangler.

Funksjons-API:

    from smath_scan import skann
    rapport = skann("sti/til/mappe")          # dict med all statistikk

Kommandolinje:

    python smath_scan.py sti/til/mappe
    python smath_scan.py sti/til/mappe -o smath_vokabular.md
"""

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

NS = "{http://smath.info/schemas/worksheet/1.0}"

# --- hva smath_writer.py stoetter i dag (hold i synk med den modulen) -------
STOTTET_OPERATORER = {"+", "-", "*", "/", "^", ":", "<", ">", "≤", "≥"}
STOTTET_FUNKSJONER = {"sqrt", "abs", "exp", "ln", "log",
                      "sin", "cos", "tan", "min", "max", "mod", "if"}

# --- SMath innebygde funksjoner (utvalg) - alt annet regnes brukerdefinert -
SMATH_INNEBYGD = {
    # matte / trigonometri
    "abs", "sign", "round", "ceiling", "floor", "trunc", "exp", "ln", "log",
    "sqrt", "sin", "cos", "tan", "cot", "asin", "acos", "atan", "acot",
    "sinh", "cosh", "tanh", "min", "max", "mod", "gcd", "lcm", "fact",
    "Re", "Im", "arg", "numden", "polyroots",
    # matrise / vektor
    "mat", "matrix", "el", "rows", "cols", "length", "T", "augment",
    "stack", "submatrix", "diag", "identity", "Ones", "vectorize", "sort",
    # programmering / struktur
    "if", "for", "while", "sum", "product", "solve", "eval", "range",
    "line", "error", "transpose",
    # oppslag / interpolasjon
    "vlookup", "hlookup", "lookup", "interp", "linterp",
}

# tegnforklaring for operatorer
OP_BETYDNING = {
    "+": "addisjon", "-": "subtraksjon / unaer minus", "*": "multiplikasjon",
    "/": "divisjon", "^": "potens", ":": "tilordning  (navn := verdi)",
    "<": "mindre enn", ">": "stoerre enn", "≤": "mindre eller lik",
    "≥": "stoerre eller lik", "=": "likhet", "≡": "likning / systemdefinisjon",
    "&": "logisk OG", "|": "logisk ELLER", "!": "logisk IKKE",
}

# rendret formel som starter med  navn(arg...) :=  -> brukerdefinert funksjon
RE_FUNKDEF = re.compile(r"^\s*([^\s(]+)\s*\([^)]*\)\s*:=")


def skann(mappe):
    """Skanner alle .sm-filer rekursivt under <mappe> og returnerer statistikk."""
    mappe = Path(mappe)
    filer = sorted(mappe.rglob("*.sm"))

    typer       = Counter()
    operatorer  = defaultdict(lambda: {"antall": 0, "filer": set()})
    funksjoner  = defaultdict(lambda: {"antall": 0, "argc": Counter(), "filer": set()})
    styles      = Counter()
    enheter     = Counter()
    brukerdef   = set()
    lesefeil    = []
    region_n    = 0

    # import her for aa unngaa hard avhengighet hvis bare skann() trengs
    try:
        from smath_reader import formler
    except ImportError:
        formler = None

    for f in filer:
        try:
            tre = ET.parse(f)
        except ET.ParseError as e:
            lesefeil.append((f.name, str(e)))
            continue

        region_n += sum(1 for _ in tre.iter(f"{NS}region"))

        for e in tre.iter(f"{NS}e"):
            ty = e.get("type")
            typer[ty] += 1
            txt = (e.text or "").strip()
            stil = e.get("style")
            if stil:
                styles[stil] += 1
            if stil == "unit":
                enheter[txt] += 1
            if ty == "operator":
                rec = operatorer[(txt, e.get("args"))]
                rec["antall"] += 1
                rec["filer"].add(f.name)
            elif ty == "function":
                rec = funksjoner[txt]
                rec["antall"] += 1
                rec["argc"][e.get("args")] += 1
                rec["filer"].add(f.name)

        # brukerdefinerte funksjoner: rendret formel paa formen  f(x) := ...
        if formler is not None:
            for uttrykk in formler(str(f)):
                m = RE_FUNKDEF.match(uttrykk)
                if m:
                    brukerdef.add(m.group(1))

    return {
        "mappe": str(mappe), "filer": filer, "antall_filer": len(filer),
        "lesefeil": lesefeil, "regioner": region_n,
        "typer": typer, "operatorer": dict(operatorer), "funksjoner": dict(funksjoner),
        "styles": styles, "enheter": enheter, "brukerdef": brukerdef,
    }


def _klassifiser_funksjon(navn, brukerdef):
    # Innebygd har forrang over brukerdef: et innebygd navn (T, Ones, ...)
    # kan ogsaa vaere definert i et ark, men er fortsatt API-relevant.
    if navn in STOTTET_FUNKSJONER:
        return "stottet"
    if navn in SMATH_INNEBYGD:
        return "innebygd"
    if navn in brukerdef:
        return "brukerdef"
    return "ukjent"          # kalt, men ikke definert i korpuset - domenespesifikk


def skriv_rapport(data, sti):
    """Skriver en markdown-rapport som kan brukes som grunnlag for API-utvidelse."""
    L = []
    w = L.append

    w("# SMath-vokabular — skannerapport\n")
    w(f"Kilde: `{data['mappe']}`  \n"
      f"Skannet **{data['antall_filer']} .sm-filer**, {data['regioner']} regioner.\n")
    if data["lesefeil"]:
        w(f"Lesefeil i {len(data['lesefeil'])} fil(er): "
          + ", ".join(n for n, _ in data["lesefeil"]) + "\n")

    # --- element-typer ---
    w("## Element-typer\n")
    w("| Type | Antall |")
    w("|------|-------:|")
    for ty, n in data["typer"].most_common():
        w(f"| `{ty}` | {n} |")
    w("")

    # --- operatorer ---
    w("## Operatorer\n")
    w("| Operator | Args | Antall | Status | Betydning |")
    w("|----------|-----:|-------:|--------|-----------|")
    for (txt, args), rec in sorted(data["operatorer"].items(),
                                   key=lambda x: -x[1]["antall"]):
        status = "støttet" if txt in STOTTET_OPERATORER else "**MANGLER**"
        w(f"| `{txt}` | {args} | {rec['antall']} | {status} "
          f"| {OP_BETYDNING.get(txt, '?')} |")
    w("")

    # --- funksjoner ---
    funk = data["funksjoner"]
    grupper = {"stottet": [], "innebygd": [], "ukjent": [], "brukerdef": []}
    for navn, rec in funk.items():
        grupper[_klassifiser_funksjon(navn, data["brukerdef"])].append((navn, rec))

    def _argc(rec):
        return ", ".join(f"{a}" for a, _ in rec["argc"].most_common())

    w("## Funksjoner\n")
    w(f"Totalt **{len(funk)}** ulike funksjonsnavn.\n")

    w("### Støttet i smath_writer i dag\n")
    w("| Funksjon | Args | Antall |")
    w("|----------|------|-------:|")
    for navn, rec in sorted(grupper["stottet"]):
        w(f"| `{navn}` | {_argc(rec)} | {rec['antall']} |")
    w("")

    w("### SMath innebygd — IKKE i smath_writer ennå\n")
    w("Dette er den prioriterte utvidelseslista.\n")
    w("| Funksjon | Args | Antall |")
    w("|----------|------|-------:|")
    for navn, rec in sorted(grupper["innebygd"]):
        w(f"| `{navn}` | {_argc(rec)} | {rec['antall']} |")
    w("")

    if grupper["ukjent"]:
        w("### Ukjente — sannsynligvis brukerdefinerte funksjoner\n")
        w("Disse er trolig definert i ark som ikke ble skannet, eller domene-"
          "spesifikke. Ikke API-relevante med mindre noen viser seg å være innebygde.\n")
        w("| Funksjon | Args | Antall |")
        w("|----------|------|-------:|")
        for navn, rec in sorted(grupper["ukjent"]):
            w(f"| `{navn}` | {_argc(rec)} | {rec['antall']} |")
        w("")

    if grupper["brukerdef"]:
        w("### Brukerdefinerte funksjoner (definert i arkene)\n")
        w("Funksjoner på formen `f(x) := ...` funnet i korpuset — ikke API-relevant.\n")
        w(", ".join(f"`{n}`" for n, _ in sorted(grupper["brukerdef"])) + "\n")

    # --- styles + enheter ---
    w("## Operand-styles\n")
    for stil, n in data["styles"].most_common():
        w(f"- `{stil}` — {n}")
    w("")
    w("## Enheter funnet\n")
    w("Kan brukes til å utvide `UNITS` i smath_writer.\n")
    w(", ".join(f"`{u}`" for u, _ in data["enheter"].most_common()) + "\n")

    # --- utvidelsesliste ---
    w("## Utvidelsesliste for smath_writer\n")
    mangler_op = [(t, a, r["antall"]) for (t, a), r in data["operatorer"].items()
                  if t not in STOTTET_OPERATORER]
    if mangler_op:
        w("**Operatorer som mangler:**\n")
        for t, a, n in sorted(mangler_op, key=lambda x: -x[2]):
            w(f"- `{t}` (args={a}, {n}×) — {OP_BETYDNING.get(t, '?')}")
        w("")
    if grupper["innebygd"]:
        w("**Innebygde funksjoner som mangler** "
          f"({len(grupper['innebygd'])} stk):\n")
        w(", ".join(f"`{n}`" for n, _ in sorted(grupper["innebygd"])) + "\n")
    w("**Merknader:**\n")
    w("- `mat` er matrisekonstruktøren — antall argumenter = rader·kolonner + 2.")
    w("- `el` er elementoppslag i matrise/vektor (2–3 argumenter).")
    w("- `min`/`max` brukes ofte med ett argument (en matrise/vektor).")
    w("- `for`, `sum`, `solve`, `range`, `line` er struktur-/programmeringsfunksjoner "
      "og krever egne byggemetoder, ikke bare et nytt funksjonsnavn.")

    Path(sti).write_text("\n".join(L), encoding="utf-8")
    return sti


def main(argv=None):
    p = argparse.ArgumentParser(description="Skann SMath-filer og kartlegg vokabular")
    p.add_argument("mappe", help="mappe med .sm-filer (skannes rekursivt)")
    p.add_argument("-o", "--out", default="smath_vokabular.md",
                   help="markdown-rapport (standard: smath_vokabular.md)")
    a = p.parse_args(argv)
    data = skann(a.mappe)
    if not data["antall_filer"]:
        print(f"Fant ingen .sm-filer under {a.mappe}", file=sys.stderr)
        return 1
    skriv_rapport(data, a.out)
    print(f"Skannet {data['antall_filer']} filer  ->  {a.out}")
    print(f"  {len(data['operatorer'])} operatorer, {len(data['funksjoner'])} funksjoner, "
          f"{len(data['enheter'])} enheter")
    return 0


if __name__ == "__main__":
    sys.exit(main())
