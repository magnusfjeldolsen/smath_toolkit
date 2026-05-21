# -*- coding: utf-8 -*-
"""
smath_reader  -  leser SMath Studio-regneark (.sm) og gjoer matematikk-
feltene (lagret i omvendt polsk notasjon) om til lesbar infiks-notasjon.

Funksjons-API:

    from smath_reader import les_regioner, formler

    for top, left, kind, innhold in les_regioner("ark.sm"):
        ...                                  # kind = "MATH" eller "TEXT"

    for f in formler("ark.sm"):
        print(f)                             # bare matematikkfeltene, lesbart

Kommandolinje:

    python smath_reader.py ark.sm            # skriver hele arket
"""

import sys
import xml.etree.ElementTree as ET

NS = "{http://smath.info/schemas/worksheet/1.0}"

# Operatorprioritet - styrer naar parenteser kan droppes.
PRI = {":": 0, "|": 0.2, "&": 0.4,
       "≡": 1, "=": 1, "<": 1, ">": 1, "≤": 1, "≥": 1,
       "+": 2, "-": 2, "*": 3, "/": 3, "^": 4, "neg": 5}


def _parse_rpn(elementer):
    """Tolker en liste <e>-elementer (RPN) -> (tekst, prioritet)."""
    stack = []

    def parn(node, ytre):
        tekst, pri = node
        return f"({tekst})" if pri < ytre else tekst

    for e in elementer:
        typ = e.get("type")
        txt = (e.text or "").strip()

        if typ == "operand":
            stack.append((txt, 99))
        elif typ == "bracket":
            continue                                  # rene visningshint
        elif typ == "operator":
            args = int(e.get("args", "2"))
            if txt == "-" and args == 1:               # unaer minus
                a = stack.pop()
                stack.append((f"-{parn(a, PRI['neg'])}", PRI["neg"]))
            elif txt == ":":                           # tilordning
                b = stack.pop(); a = stack.pop()
                stack.append((f"{a[0]} := {b[0]}", PRI[":"]))
            elif txt in ("≡", "="):                    # likning
                b = stack.pop(); a = stack.pop()
                stack.append((f"{a[0]} = {b[0]}", PRI.get(txt, 1)))
            else:                                      # binaer operator
                p = PRI.get(txt, 3)
                b = stack.pop(); a = stack.pop()
                hp = p + 1 if txt in ("-", "/") else p
                stack.append((f"{parn(a, p)} {txt} {parn(b, hp)}", p))
        elif typ == "function":
            args = int(e.get("args", "1"))
            argv = [stack.pop() for _ in range(args)][::-1]
            if txt == "mat":                           # matrise
                celler = argv[:-2]
                stack.append(("[" + "; ".join(c[0] for c in celler) + "]", 99))
            else:
                stack.append((f"{txt}(" + ", ".join(a[0] for a in argv) + ")", 99))
        else:
            raise ValueError(f"Ukjent elementtype: {typ}")

    return stack[-1] if stack else ("", 99)


def les_regioner(sti):
    """Returnerer alle regioner som (top, left, kind, innhold), sortert ovenfra."""
    tre = ET.parse(sti)
    regioner = []
    for r in tre.getroot().iter(f"{NS}region"):
        top = int(r.get("top", "0"))
        left = int(r.get("left", "0"))
        math = r.find(f"{NS}math")
        text = r.find(f"{NS}text")
        if math is not None:
            inp = math.find(f"{NS}input")
            if inp is None:
                continue
            uttrykk, _ = _parse_rpn(list(inp))
            regioner.append((top, left, "MATH", uttrykk))
        elif text is not None:
            innhold = "".join(text.itertext()).strip().replace("\n", " ")
            regioner.append((top, left, "TEXT", innhold))
    regioner.sort(key=lambda x: (x[0], x[1]))
    return regioner


def formler(sti):
    """Returnerer bare matematikkfeltene som lesbare strenger, i dokumentrekkefoelge."""
    return [innhold for _, _, kind, innhold in les_regioner(sti) if kind == "MATH"]


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("Bruk: python smath_reader.py <fil.sm>", file=sys.stderr)
        return 1
    for top, left, kind, innhold in les_regioner(argv[0]):
        merke = "  " if kind == "MATH" else "# "
        print(f"[{top:5d},{left:4d}] {merke}{innhold}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
