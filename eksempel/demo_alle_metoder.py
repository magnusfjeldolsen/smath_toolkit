# -*- coding: utf-8 -*-
"""
Demonstrasjonsark som bruker HVER metode i Worksheet-API-et og hele den
utvidede uttrykkssyntaksen (operatorer, funksjoner med variabel aritet,
nye enheter, matriser).

Kjoer:    python demo_alle_metoder.py
Resultat: "Demo - alle metoder.sm"  -  aapne i SMath og kontroller at alt regner.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from smath_writer import Worksheet

ws = Worksheet(tittel="DEMO — alle metoder i smath-toolkit")
ws.text("Hvert felt nedenfor bruker en API-metode eller et nytt syntaks-"
        "element. Åpne arket i SMath og sjekk at verdiene til høyre regnes ut.")

# ---- ws.heading + ws.assign : tall, enheter, grunnregning -----------------
ws.heading("1  Tall, enheter og grunnregning")
ws.assign("a := 3",                       comment="dimensjonsløst tall")
ws.assign("b := 4",                       comment="dimensjonsløst tall")
ws.assign("L := 5 * m",      unit="m",    comment="lengde med enhet")
ws.assign("F := 10 * kN",    unit="kN",   comment="kraft med enhet")
ws.assign("c := sqrt( a ^ 2 + b ^ 2 )",   comment="potens + sqrt  ->  5")
ws.assign("neg := -b + a",                comment="unær minus  ->  -1")

# ---- funksjoner: trig, round (variabel aritet), min, abs, sign ------------
ws.heading("2  Funksjoner (variabel aritet)")
ws.assign("α := 30 * deg",   unit="deg",  comment="vinkel — ny enhet 'deg'")
ws.assign("dx := L * cos( α )", unit="m", comment="cos  ->  4.33 m")
ws.assign("dy := L * sin( α )", unit="m", comment="sin  ->  2.5 m")
ws.assign("r2 := round( 3.14159 , 2 )",   comment="round med 2 argument  ->  3.14")
ws.assign("r0 := round( 3.14159 )",       comment="round med 1 argument  ->  3")
ws.assign("mn := min( a , b , c )",        comment="min med 3 argument  ->  3")
ws.assign("ab := abs( neg )",              comment="abs  ->  1")
ws.assign("sg := sign( neg )",             comment="sign  ->  -1")

# ---- ws.check : logiske operatorer & og | ---------------------------------
ws.heading("3  Logikk og sammenligning  ( &  | )")
ws.assign("x := 3.5",                      comment="testverdi")
ws.check("Sjekk.intervall", "( x > 3 ) & ( x < 4 )",
         naar_sann="i intervallet (3,4)", naar_usann="utenfor",
         comment="logisk OG mellom to sammenligninger")
ws.check("Sjekk.eller", "( a > b ) | ( c > b )",
         naar_sann="minst en stoerre enn b", naar_usann="ingen",
         comment="logisk ELLER")

# ---- ws.matrix + el : matriser --------------------------------------------
ws.heading("4  Matriser  (ws.matrix + el)")
ws.matrix("K", [[1, 0],
                [0, 1]],                   comment="2x2 enhetsmatrise (radvis)")
ws.matrix("v", [["F"],
                ["2 * F"]],                comment="kolonnevektor 2x1")
ws.assign("K11 := el( K , 1 , 1 )",        comment="elementoppslag  ->  1")
ws.assign("v2 := el( v , 2 , 1 )", unit="kN", comment="andre element  ->  20 kN")

# ---- realistisk kapasitetssjekk -------------------------------------------
ws.heading("5  Liten kapasitetssjekk (realistisk bruk)")
ws.assign("b.w := 300 * mm",  unit="mm",   comment="bjelkebredde")
ws.assign("h := 500 * mm",    unit="mm",   comment="bjelkehøyde")
ws.assign("W := b.w * h ^ 2 / 6",          comment="elastisk motstandsmoment")
ws.assign("f.yd := 355 * MPa / 1.05", unit="MPa", comment="dim. flytegrense")
ws.assign("M.Rd := W * f.yd",              comment="momentkapasitet")
ws.assign("M.Ed := 40 * kN * m",           comment="dim. moment")
ws.check("Sjekk.moment", "M.Ed < M.Rd",
         naar_sann="OK - kapasitet tilstrekkelig", naar_usann="IKKE OK",
         comment="krav  M.Ed < M.Rd")

# ---- ws.show + ws.spacer : oppsummering -----------------------------------
ws.heading("6  Oppsummering  (ws.show)")
ws.spacer(6)
for var, forkl in [("c", "hypotenus"), ("mn", "minste av a,b,c"),
                   ("K11", "matriseelement K(1,1)"), ("v2", "vektorelement v(2)"),
                   ("M.Rd", "momentkapasitet"), ("Sjekk.moment", "kapasitetssjekk")]:
    ws.show(var, comment=forkl)

ut = Path(__file__).resolve().parent / "Demo - alle metoder.sm"
ws.save(ut)
print("Skrev", ut)
