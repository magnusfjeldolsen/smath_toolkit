# -*- coding: utf-8 -*-
"""
Eksempel paa bruk av smath-toolkit.

Bygger et komplett SMath-regneark for rammekriterium for spissbaerende
staalroerspeler til fjell (Peleveiledningen 2019, kap. 4) med Worksheet-API-et.

Kjoer:   python lag_rammekriterium.py
Resultat: Rammekriterium Fjell.sm  (i samme mappe)
"""

import sys
from pathlib import Path

# gjoer smath_writer importerbar naar eksempelet kjoeres direkte
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from smath_writer import Worksheet

ws = Worksheet(tittel="RAMMEKRITERIUM  -  Spissbaerende staalroerspeler til fjell")
ws.text("Iht. Peleveiledningen 2019, kap. 4. Janbus rammeformel (4-8/4-10) er "
        "utelatt - den gjelder ikke under innmeisling i berg (kap. 4.2.4). "
        "Kriteriet bygger paa stoetboelgeteori (4.6), maks fallhoeyde (4.7) og "
        "kontrollslag-kraft (4.2.4).")

ws.heading("INPUT  -  PEL")
ws.assign("L.pel := 19 * m",    unit="m",   comment="Pelelengde ved ramming")
ws.assign("D.pel := 813 * mm",  unit="mm",  comment="Pelens ytre diameter")
ws.assign("t.gods := 14 * mm",  unit="mm",  comment="Godstykkelse")
ws.assign("f.yk := 355 * MPa",  unit="MPa", comment="Karakteristisk flytegrense, staal")
ws.assign("γ.s := 1.05",                    comment="Materialfaktor staal (NS-EN 1993)")
ws.assign("E.s := 210 * GPa",   unit="GPa", comment="Elastisitetsmodul, staal")
ws.assign("ρ.s := 7850 * kg / m ^ 3",       comment="Densitet, staal")
ws.assign("f.yd := f.yk / γ.s", unit="MPa", comment="Dim. flytegrense:  f.yd = f.yk / γ.s")
ws.assign("A.s := π * t.gods * ( D.pel - t.gods )",
          comment="Tverrsnittsareal staal (tynnvegget roer):  A ≈ π·t·(D−t)")

ws.heading("INPUT  -  RAMMEUTSTYR")
ws.assign("H := 1 * m",  unit="m", comment="Loddets fallhoeyde (kontrolleres mot h.max / h.kontroll)")
ws.assign("f.0 := 1.2",  comment="Utstyrsfaktor (4-51): 1,0-1,2 effektivt / 0,7-0,8 konv. / 0,5-0,6 lett")
ws.assign("f.w := 1.8",  comment="Boelgekorreksjon (Tabell 4-14): trykk ved sluttramming = 1,3-1,8")

ws.heading("TVERRSNITTSKLASSE  -  forutsetning for stoetboelgeformlene")
ws.assign("ε := sqrt ( 235 * MPa / f.yk )",
          comment="Tverrsnittsklasse-parameter:  ε = √(235/f.yk)")
ws.check("TUBE.KLASSE", "D.pel / t.gods > 90 * ε ^ 2",
         naar_sann="KLASSE 4 - stotbolgeformlene maa modifiseres",
         naar_usann="TVERRSNITT OK - klasse 3 eller lavere",
         comment="Krav D/t ≤ 90·ε² gir klasse ≤ 3 (forutsetning for 4-51/4-52)")

ws.heading("RAMMESPENNINGER  -  Peleveiledningen kap. 4.6")
ws.assign("σ.s.0 := f.0 * sqrt ( ρ.s * g.e * H * E.s )", unit="MPa",
          comment="Frontspenning stoetboelge - formel (4-51):  σ0 = f0·√(g·h·ρ·E)")
ws.assign("σ.s.max := f.w * σ.s.0", unit="MPa",
          comment="Maksimal rammespenning - formel (4-52):  σmax = fw·σ0")

ws.heading("SPENNINGSKONTROLL  -  pelen skal ikke overrammes")
ws.assign("σ.dr := f.yd", unit="MPa",
          comment="Dim. dynamisk fasthet (avsnitt 7.6). Kontrollslag: kan settes 1,25·f.yk")
ws.check("Sjekk.spenning", "σ.s.max > σ.dr",
         naar_sann="OVERRAMMING - sigma.max over sigma.dr",
         naar_usann="OK - sigma.max under sigma.dr",
         comment="Krav:  σ.s.max ≤ σ.dr  (formel 4-52)")

ws.heading("MAKSIMAL FALLHOEYDE  -  Peleveiledningen kap. 4.7")
ws.assign("h.max := σ.dr ^ 2 / ( ρ.s * g.e * E.s * ( f.0 * f.w ) ^ 2 )", unit="m",
          comment="Maks fallhoeyde - formel (4-54):  hmax = σdr²/(ρ·g·E·(f0·fw)²)")
ws.check("Sjekk.fallhoyde", "H > h.max",
         naar_sann="H OVER h.max - REDUSER FALLHOEYDE",
         naar_usann="OK - H under h.max",
         comment="Krav:  H ≤ h.max  (4-54)")

ws.heading("BAEREEVNE PAA BERG  -  Peleveiledningen formel (4-19)")
ws.assign("σ.tf := 150 * MPa", unit="MPa", comment="Bergets enaksiale trykkfasthet - PROSJEKTSPESIFIKK")
ws.assign("N.s := 4.0",  comment="Baereevnefaktor, pel kriterierammet i berg (4.2.4)")
ws.assign("γ.t := 1.1",  comment="Partialfaktor for motstand (avsnitt 1.10.11)")
ws.assign("ξ := 1.0",    comment="Korrelasjonsfaktor (avsnitt 1.10.6/1.10.9)")
ws.assign("A.spiss := A.s", comment="Kontaktareal spiss/dubb mot berg (juster til dubbareal)")
ws.assign("q.b.d := σ.tf * N.s / ( γ.t * ξ )", unit="MPa",
          comment="Formel (4-19):  qb;d = σtf·Ns/(γt·ξ)")
ws.assign("R.b.d := q.b.d * A.spiss", unit="kN",
          comment="Dim. baereevne paa berg. Sammenlign med Nc,Rd (kap. 1.11).")

ws.heading("RAMMEKRITERIUM  -  KONTROLLSLAG  (Peleveiledningen kap. 4.2.4)")
ws.assign("R.c.d := 5000 * kN", unit="kN",
          comment="Pelens dim. baereevne/last - PROSJEKTSPESIFIKK = min(R.b.d, Nc,Rd)")
ws.assign("F.krav := 1.25 * R.c.d", unit="kN",
          comment="Noedvendig kraft paa berg = 1,25·R.c.d  (4.2.4, ref [1.4])")
ws.assign("σ.krav := F.krav / A.s", unit="MPa",
          comment="Noedvendig stoetboelgespenning for aa oppnaa F.krav")
ws.assign("h.kontroll := ( σ.krav / ( f.0 * f.w ) ) ^ 2 / ( ρ.s * g.e * E.s )", unit="m",
          comment="Formel (4-52) loest for fallhoeyde -> noedvendig kontrollslag-fallhoeyde")
ws.assign("F.berg := σ.s.max * A.s", unit="kN",
          comment="Faktisk kraft paa berg ved fallhoeyde H:  F = σ.s.max·A.s")
ws.check("Sjekk.kraft", "F.berg > F.krav",
         naar_sann="OK - kraft paa berg over 1.25 R.c.d",
         naar_usann="IKKE OK - oek fallhoeyde mot h.kontroll",
         comment="Krav:  F.berg ≥ F.krav")

ws.heading("OPPSUMMERING  -  KAPASITETER OG KRAV")
for varnavn, forklaring in [
    ("σ.s.max",        "Maksimal rammespenning (4-52)"),
    ("σ.dr",           "Kapasitet: dim. dynamisk fasthet"),
    ("Sjekk.spenning", "KRAV: σ.s.max ≤ σ.dr"),
    ("h.max",          "Maks tillatt fallhoeyde (4-54)"),
    ("Sjekk.fallhoyde","KRAV: H ≤ h.max"),
    ("h.kontroll",     "Noedvendig kontrollslag-fallhoeyde"),
    ("R.b.d",          "Dim. baereevne paa berg (4-19)"),
    ("F.krav",         "Noedvendig kraft paa berg = 1,25·R.c.d"),
    ("F.berg",         "Faktisk kraft paa berg ved H"),
    ("Sjekk.kraft",    "KRAV: F.berg ≥ F.krav"),
    ("TUBE.KLASSE",    "KRAV: D/t ≤ 90·ε²"),
]:
    ws.show(varnavn, comment=forklaring)

ut = Path(__file__).resolve().parent / "Rammekriterium Fjell.sm"
ws.save(ut)
print("Skrev", ut)
