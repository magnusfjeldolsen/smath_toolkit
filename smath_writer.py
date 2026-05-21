# -*- coding: utf-8 -*-
"""
smath_writer  -  bygger SMath Studio-regneark (.sm) programmatisk.

SMath lagrer hvert matematikkfelt i omvendt polsk notasjon (RPN) som en
liste <e>-elementer. Denne modulen tilbyr:

  * en liten infiks -> RPN-kompilator (vanlig matematisk notasjon inn),
  * en Worksheet-klasse med automatisk vertikal layout.

Eksempel:

    from smath_writer import Worksheet

    ws = Worksheet(tittel="Min beregning")
    ws.heading("INPUT")
    ws.assign("b := 300 * mm",        unit="mm", comment="Bredde")
    ws.assign("h := 500 * mm",        unit="mm", comment="Hoeyde")
    ws.assign("A := b * h",           unit="mm", comment="Areal")
    ws.show("A",                      comment="Resultat")
    ws.check("Sjekk", "A > 100000 * mm ^ 2",
             naar_sann="OK", naar_usann="FOR LITEN")
    ws.save("min_beregning.sm")

Stoettet uttrykkssyntaks:
  operatorer   + - * / ^ , sammenligning < > <= >= , logikk & | ,
               likning == (lagres som ≡) , unaer minus -x
  funksjoner   ethvert  navn(arg, ...)  - innebygd eller brukerdefinert.
               Antall argumenter telles automatisk (komma-separert).
  enheter      tokens i UNITS (m, mm, MPa, kN, deg, ...) - utvid ved behov
  strenger     "tekst i doble anfoerselstegn"
  tilordning   navn := uttrykk

Begrensninger: se README.md. SMath .sm-formatet er reversutviklet fra
SMath 1.3.0.9126 - kontroller alltid at filen aapner i SMath.
"""

import re
import uuid
import xml.etree.ElementTree as ET

NS = "http://smath.info/schemas/worksheet/1.0"
ET.register_namespace("", NS)

# Enheter som gjenkjennes i uttrykk. Utvid listen ved behov.
UNITS = {
    "m", "mm", "cm", "km", "Pa", "kPa", "MPa", "GPa",
    "N", "kN", "MN", "kg", "g", "g.e", "tonne", "s", "J", "kJ",
    "deg", "rad", "K", "W", "Hz", "day",
}

# Operatorprioritet. 'u-' er unaer minus.
PREC = {"|": 0.2, "&": 0.4,
        "<": 1, ">": 1, "<=": 1, ">=": 1, "≤": 1, "≥": 1,
        "=": 1, "==": 1, "≡": 1,
        "+": 2, "-": 2, "*": 3, "/": 3, "u-": 3.5, "^": 4}
HOEYRE = {"^"}                                  # hoeyre-assosiative operatorer

# Kjente funksjonsnavn (informativt - kompilatoren tillater ethvert navn(...)
# og teller argumentene selv, saa ogsaa brukerdefinerte funksjoner virker).
FUNKSJONER = {
    "sqrt", "abs", "exp", "ln", "log", "sign", "round", "ceiling", "floor",
    "sin", "cos", "tan", "cot", "asin", "acos", "atan", "acot",
    "min", "max", "mod", "if", "eval", "sum",
    "mat", "matrix", "el", "rows", "cols", "length", "T", "Ones",
    "vlookup", "vectorize", "range", "solve", "for", "line",
}

# SMath-tegn for operatorer som skrives annerledes enn ascii.
SMATH_OP = {"<=": "≤", ">=": "≥", "==": "≡", "=": "≡"}


# ---------------------------------------------------------------- tokenisering
_TOKEN = re.compile(r"""
      \s+                                            # mellomrom
    | "[^"]*"                                        # streng
    | \d+\.?\d*(?:[eE][+-]?\d+)?                      # tall
    | [^\W\d][\w.]*                                  # navn (variabel/enhet/funksjon)
    | :=|<=|>=|==|[-+*/^(),<>=&|≡≤≥]                  # operatorer / tegn
""", re.VERBOSE | re.UNICODE)

# alle tegn/tegnsekvenser som er operatorer eller skilletegn
_OP_TEGN = set("+-*/^(),<>=&|≡≤≥") | {":=", "<=", ">=", "=="}


def _tokeniser(s):
    """Deler uttrykk i (type, tekst)-par."""
    ut = []
    for m in _TOKEN.finditer(s):
        t = m.group(0)
        if t.isspace():
            continue
        if t[0] == '"':
            ut.append(("STR", t[1:-1]))
        elif t[0].isdigit():
            ut.append(("NUM", t))
        elif t in _OP_TEGN:
            ut.append(("OP", t))
        else:
            ut.append(("ID", t))
    return ut


# ---------------------------------------------------------------- infiks -> RPN
def til_rpn(uttrykk, units=UNITS):
    """Kompilerer et infiks-uttrykk til en liste RPN-elementer.

    Funksjonskall (`navn(...)`) gjenkjennes for ethvert navn, og antall
    argumenter telles via komma slik at variabel aritet stoettes.
    """
    tokens = _tokeniser(uttrykk)
    ut, ops, argc = [], [], []                       # argc: argumentteller pr. '('
    forrige = None                                   # for aa skille unaer minus

    def er_unaer():
        return forrige is None or forrige in ("op", "(", ",")

    for i, (typ, tekst) in enumerate(tokens):
        if typ == "NUM":
            ut.append(("num", tekst));  forrige = "val"
        elif typ == "STR":
            ut.append(("str", tekst));  forrige = "val"
        elif typ == "ID":
            neste = tokens[i + 1][1] if i + 1 < len(tokens) else None
            if neste == "(":                          # ethvert navn( -> funksjon
                ops.append(("func", tekst));  forrige = "func"
            elif tekst in units:
                ut.append(("unit", tekst));  forrige = "val"
            else:
                ut.append(("var", tekst));  forrige = "val"
        elif tekst == "(":
            ops.append(("(", "("));  argc.append(0);  forrige = "("
        elif tekst == ")":
            while ops and ops[-1][0] != "(":
                ut.append(ops.pop())
            if not ops:
                raise ValueError(f"Ubalanserte parenteser i: {uttrykk}")
            ops.pop()                                # fjern '('
            n = argc.pop() if argc else 0
            if ops and ops[-1][0] == "func":
                ut.append(("func", ops.pop()[1], n + 1))   # aritet = kommaer + 1
            forrige = "val"
        elif tekst == ",":
            while ops and ops[-1][0] != "(":
                ut.append(ops.pop())
            if argc:
                argc[-1] += 1
            forrige = ","
        else:                                        # operator
            op = tekst
            if op == ":=":
                raise ValueError("':=' kan ikke staa inne i et uttrykk - bruk kompiler()")
            if op == "-" and er_unaer():
                ops.append(("uop", "u-"))            # unaer: skyves rett paa
                forrige = "op"
                continue
            if op not in PREC:
                raise ValueError(f"Ukjent operator '{op}' i: {uttrykk}")
            p = PREC[op]
            while ops and ops[-1][0] in ("op", "uop"):
                tp = PREC[ops[-1][1]]
                if tp > p or (tp == p and op not in HOEYRE):
                    ut.append(ops.pop())
                else:
                    break
            ops.append(("op", op))
            forrige = "op"

    while ops:
        if ops[-1][0] == "(":
            raise ValueError(f"Ubalanserte parenteser i: {uttrykk}")
        ut.append(ops.pop())
    return ut


def _e(typ, tekst, **attrs):
    el = ET.Element(f"{{{NS}}}e")
    el.set("type", typ)
    for k, v in attrs.items():
        el.set(k, v)
    el.text = tekst
    return el


def rpn_til_elementer(rpn):
    """Gjoer RPN-listen om til SMath <e>-elementer."""
    els = []
    for item in rpn:
        kind = item[0]
        if kind in ("num", "var"):
            els.append(_e("operand", item[1]))
        elif kind == "str":
            els.append(_e("operand", item[1], style="string"))
        elif kind == "unit":
            els.append(_e("operand", item[1], style="unit"))
        elif kind == "op":
            els.append(_e("operator", SMATH_OP.get(item[1], item[1]), args="2"))
        elif kind == "uop":
            els.append(_e("operator", "-", args="1"))
        elif kind == "func":
            els.append(_e("function", item[1], args=str(item[2])))
        else:
            raise ValueError(f"Ukjent RPN-element: {kind}")
    return els


def kompiler(linje, units=UNITS):
    """Kompilerer 'navn := uttrykk' eller et frittstaaende uttrykk til <e>-liste."""
    if ":=" in linje:
        navn, uttrykk = linje.split(":=", 1)
        els = [_e("operand", navn.strip())]
        els += rpn_til_elementer(til_rpn(uttrykk, units))
        els.append(_e("operator", ":", args="2"))
        return els
    return rpn_til_elementer(til_rpn(linje, units))


# ---------------------------------------------------------------- Worksheet
class Worksheet:
    """Bygger et SMath-regneark med automatisk vertikal layout."""

    MARG_X    = 18        # venstrekant for overskrifter / tekst
    MATH_X    = 27        # venstrekant for matematikkfelt
    KOMMENT_X = 300       # venstrekant for forklaringer

    def __init__(self, tittel=None, units=None, ppi=96):
        self.units = set(units) if units else set(UNITS)
        self.ppi = ppi
        self._regioner = []
        self._y = 12
        if tittel:
            self.text(tittel, bold=True, height=26)
            self._y += 8

    # -- interne byggere ---------------------------------------------------
    def _region(self, left, width, height):
        r = ET.Element(f"{{{NS}}}region")
        r.set("left", str(left));  r.set("top", str(self._y))
        r.set("width", str(width)); r.set("height", str(height))
        r.set("color", "#000000"); r.set("fontSize", "10")
        r.tail = "\n    "
        self._regioner.append(r)
        return r

    def _math(self, left, width, height, els, unit=None):
        r = self._region(left, width, height)
        math = ET.SubElement(r, f"{{{NS}}}math")
        inp = ET.SubElement(math, f"{{{NS}}}input")
        for el in els:
            inp.append(el)
        if unit:
            c = ET.SubElement(math, f"{{{NS}}}contract")
            c.append(_e("operand", unit, style="unit"))
        return r

    def _tekst(self, left, width, height, innhold, bold):
        r = self._region(left, width, height)
        t = ET.SubElement(r, f"{{{NS}}}text")
        t.set("lang", "eng"); t.set("fontFamily", "Arial"); t.set("fontSize", "10")
        if bold:
            t.set("bold", "true")
        p = ET.SubElement(ET.SubElement(t, f"{{{NS}}}content"), f"{{{NS}}}p")
        if bold:
            p.set("bold", "true")
        p.text = innhold
        return r

    # -- offentlig API -----------------------------------------------------
    def text(self, innhold, bold=False, width=720, height=None):
        """Legger til et fritt tekstfelt."""
        if height is None:
            height = 22 + 16 * (len(innhold) // 95)
        self._tekst(self.MARG_X, width, height, innhold, bold)
        self._y += height + 14
        return self

    def heading(self, innhold):
        """Legger til en seksjonsoverskrift."""
        self._tekst(self.MARG_X, 720, 26, "►  " + innhold, bold=True)
        self._y += 42
        return self

    def assign(self, linje, unit=None, comment=None):
        """Legger til en beregningslinje, f.eks. 'A := b * h'."""
        rad = self._y
        self._math(self.MATH_X, 250, 34, kompiler(linje, self.units), unit)
        if comment:
            self._y = rad + 4
            self._tekst(self.KOMMENT_X, max(180, len(comment) * 6), 24, comment, False)
        self._y = rad + 40
        return self

    def show(self, varnavn, comment=None):
        """Viser verdien til en variabel (SMath evaluerer 'navn = verdi')."""
        rad = self._y
        self._math(self.MATH_X, 250, 30, [_e("operand", varnavn)])
        if comment:
            self._y = rad + 4
            self._tekst(self.KOMMENT_X, max(180, len(comment) * 6), 24, comment, False)
        self._y = rad + 38
        return self

    def check(self, navn, betingelse, naar_sann="OK", naar_usann="IKKE OK", comment=None):
        """Legger til en if-sjekk: navn := if(betingelse, naar_sann, naar_usann)."""
        rad = self._y
        els = ([_e("operand", navn)]
               + rpn_til_elementer(til_rpn(betingelse, self.units))
               + [_e("operand", naar_sann, style="string"),
                  _e("operand", naar_usann, style="string"),
                  _e("function", "if", args="3"),
                  _e("operator", ":", args="2")])
        self._math(self.MATH_X, 340, 32, els)
        if comment:
            self._y = rad + 4
            self._tekst(self.KOMMENT_X + 110, max(180, len(comment) * 6), 24, comment, False)
        self._y = rad + 40
        return self

    def matrix(self, navn, rader, comment=None):
        """Legger til en matrise:  navn := mat(...).

        `rader` er en liste av lister (én indre liste per rad). Cellene kan
        være tall, variabelnavn eller uttrykk. SMath fyller radvis.

            ws.matrix("K", [[1, 0],
                            [0, 1]])
            ws.matrix("v", [["F.x"], ["F.y"]])    # kolonnevektor
        """
        rows = len(rader)
        cols = len(rader[0]) if rows else 0
        for r in rader:
            if len(r) != cols:
                raise ValueError("Alle rader må ha like mange kolonner")
        rad_y = self._y
        els = [_e("operand", navn)]
        for r in rader:                                # radvis (row-major)
            for celle in r:
                els += rpn_til_elementer(til_rpn(str(celle), self.units))
        els += [_e("operand", str(rows)), _e("operand", str(cols)),
                _e("function", "mat", args=str(rows * cols + 2)),
                _e("operator", ":", args="2")]
        h = max(34, rows * 20 + 10)
        self._math(self.MATH_X, max(250, cols * 110), h, els)
        if comment:
            self._y = rad_y + 4
            self._tekst(self.KOMMENT_X, max(180, len(comment) * 6), 24, comment, False)
        self._y = rad_y + h + 8
        return self

    def spacer(self, h=20):
        """Litt loddrett luft."""
        self._y += h
        return self

    # -- lagring -----------------------------------------------------------
    def _settings(self):
        s = ET.Element(f"{{{NS}}}settings"); s.set("ppi", str(self.ppi))
        ident = ET.SubElement(s, f"{{{NS}}}identity")
        ET.SubElement(ident, f"{{{NS}}}id").text = str(uuid.uuid4())
        ET.SubElement(ident, f"{{{NS}}}revision").text = "1"
        calc = ET.SubElement(s, f"{{{NS}}}calculation")
        for tag, val in (("precision", "4"), ("exponentialThreshold", "5"),
                         ("trailingZeros", "false"), ("significantDigitsMode", "false"),
                         ("mixedNumbers", "false"), ("roundingMode", "0"),
                         ("approximateEqualAccuracy", "3"), ("fractions", "decimal")):
            ET.SubElement(calc, f"{{{NS}}}{tag}").text = val
        pm = ET.SubElement(s, f"{{{NS}}}pageModel")
        for k, v in (("active", "false"), ("viewMode", "2"), ("printGrid", "false"),
                     ("printAreas", "true"), ("simpleEqualsOnly", "false"),
                     ("printBackgroundImages", "true")):
            pm.set(k, v)
        paper = ET.SubElement(pm, f"{{{NS}}}paper")
        paper.set("id", "1"); paper.set("orientation", "Portrait")
        paper.set("width", "850"); paper.set("height", "1100")
        marg = ET.SubElement(pm, f"{{{NS}}}margins")
        for k, v in (("left", "39"), ("right", "39"), ("top", "49"), ("bottom", "49")):
            marg.set(k, v)
        ET.SubElement(pm, f"{{{NS}}}backgrounds")
        deps = ET.SubElement(s, f"{{{NS}}}dependencies")
        for navn, guid in (
            ("SMath Core",        "a37cba83-b69c-4c71-9992-55ff666763bd"),
            ("MathRegion",        "02f1ab51-215b-466e-a74d-5d8b1cf85e8d"),
            ("TextRegion",        "485d28c5-349a-48b6-93be-12a35a1c1e39"),
            ("SpecialFunctions",  "2814e667-4e12-48b1-8d51-194e480eabc5"),
        ):
            a = ET.SubElement(deps, f"{{{NS}}}assembly")
            a.set("name", navn); a.set("version", "1.73.9126.0"); a.set("guid", guid)
        return s

    def save(self, sti):
        """Skriver regnearket til en .sm-fil."""
        rot = ET.Element(f"{{{NS}}}worksheet")
        rot.append(self._settings())
        reg = ET.SubElement(rot, f"{{{NS}}}regions")
        reg.set("type", "content")
        for r in self._regioner:
            reg.append(r)
        body = ET.tostring(rot, encoding="unicode")
        with open(sti, "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n')
            f.write('<?application progid="SMath Solver" version="1.3.0.9126"?>\n')
            f.write(body)
        return sti
