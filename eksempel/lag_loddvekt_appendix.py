# -*- coding: utf-8 -*-
"""
Bygger en variant av "Rammekriterium Fjell.sm" med et APPENDIX nederst som
anslaar noedvendig loddvekt for aa faa en lang nok stoetboelge ned til berg.

Hovedarket (stoetboelgeteori, maks fallhoeyde, kontrollslag-kraft) er en tro
kopi av gjeldende "Rammekriterium Fjell.sm" (L=15 m, H=1,05 m, R.c.d=6100 kN,
ksi=1,4). Appendikset er nytt.

Bakgrunn: frontspenningen (4-51/4-52) er UAVHENGIG av loddets masse - den gir
stoetboelgens AMPLITUDE. Loddmassen styrer stoetboelgens LENGDE/varighet. For
pel til berg maa boelgen vaere lang nok til at spissrefleksjonen rekker aa
bygge opp kraften (Peleveiledningen kap. 17.3.1: "en fordel med en lang
stoetboelge ... et tungt lodd er derfor aa foretrekke").

Fysikk (stivt lodd mot halvuendelig stang):
  c   = sqrt(E/rho)                boelgehastighet i pel
  z   = rho*c*A                    pelens akustiske impedans
  tau = M_lodd / z                 kontakt-/pulsvarighet (F(t)=z*v0*exp(-t/tau))
  lam = c*tau = M_lodd/(rho*A)     romlig boelgelengde = (M_lodd/m_pel)*L
  t_rundtur = 2*L/c                tid topp -> spiss -> topp
Krav "lang boelge": tau >= k*t_rundtur/2  =>  M_lodd >= k*rho*A*L = k*m_pel
  k=1: boelgen rekker spiss (absolutt minimum, ~ "loddvekt >= pelvekt")
  k=2: boelgen dekker full rundtur (anbefalt for berg)

Kjoer:   python lag_loddvekt_appendix.py
Resultat: "Rammekriterium Fjell - Loddvekt Appendix.sm" i prosjektmappa.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from smath_writer import Worksheet

ws = Worksheet(tittel="RAMMEKRITERIUM  -  Spissbærende stålrørspeler til fjell  (med loddvekt-appendix)")
ws.text("Iht. Peleveiledningen 2019, kap. 4. Janbus rammeformel (4-8/4-10) er "
        "utelatt - den gjelder ikke under innmeisling i berg (kap. 4.2.4). "
        "Kriteriet bygger på støtbølgeteori (4.6), maks fallhøyde (4.7) og "
        "kontrollslag-kraft (4.2.4). APPENDIX nederst: nødvendig loddvekt for "
        "tilstrekkelig bølgelengde.")

# ===================================================================== HOVEDARK
ws.heading("INPUT  -  PEL")
ws.assign("L.pel := 15 * m",    unit="m",   comment="Pelelengde ved ramming")
ws.assign("D.pel := 813 * mm",  unit="mm",  comment="Pelens ytre diameter")
ws.assign("t.gods := 14 * mm",  unit="mm",  comment="Godstykkelse")
ws.assign("f.yk := 355 * MPa",  unit="MPa", comment="Karakteristisk flytegrense, stål")
ws.assign("γ.s := 1.05",                    comment="Materialfaktor stål (NS-EN 1993-1-1 / -5)")
ws.assign("E.s := 210 * GPa",   unit="GPa", comment="Elastisitetsmodul, stål")
ws.assign("ρ.s := 7850 * kg / m ^ 3",       comment="Densitet, stål")
ws.assign("f.yd := f.yk / γ.s", unit="MPa", comment="Dimensjonerende flytegrense:  f.yd = f.yk / γ.s")
ws.assign("A.s := π * t.gods * ( D.pel - t.gods )", unit="mm",
          comment="Tverrsnittsareal stål (tynnvegget rør):  A ≈ π·t·(D−t)")
ws.assign("D.spiss.ytre := 250 * mm",  unit="mm", comment="Ytre diameter spiss/dubb")
ws.assign("t.gods.spiss := 40 * mm",   unit="mm", comment="Godstykkelse spiss/dubb")
ws.assign("D.spiss.indre := D.spiss.ytre - 2 * t.gods.spiss", unit="mm")
ws.assign("A.spiss := π / 4 * ( D.spiss.ytre ^ 2 - D.spiss.indre ^ 2 )", unit="mm",
          comment="Kontaktareal spiss/dubb mot berg")

ws.heading("INPUT  -  RAMMEUTSTYR")
ws.assign("H := 1.05 * m", unit="m",
          comment="Loddets fallhøyde (startverdi - kontrolleres mot h.max og h.kontroll)")
ws.assign("f.0 := 1.2",
          comment="Utstyrsfaktor (4-51): 1,0-1,2 effektivt / 0,7-0,8 konv. fall-lodd / 0,5-0,6 lette lodd")
ws.assign("f.w := 1.8",
          comment="Bølgekorreksjon (Tabell 4-14): trykk ved sluttramming, betydelig spissmotstand = 1,3-1,8")

ws.heading("TVERRSNITTSKLASSE  -  forutsetning for støtbølgeformlene")
ws.assign("ε := sqrt ( 235 * MPa / f.yk )",
          comment="Tverrsnittsklasse-parameter:  ε = √(235/f.yk)  [NS-EN 1993-1-1]")
ws.check("TUBE.KLASSE", "D.pel / t.gods > 90 * ε ^ 2",
         naar_sann="KLASSE 4 - stotbolgeformlene må modifiseres",
         naar_usann="TVERRSNITT OK - klasse 3 eller lavere",
         comment="Krav D.pel/t.gods ≤ 90·ε² gir klasse ≤ 3 (forutsetning for 4-51/4-52)")
ws.assign("D.pel / t.gods / ( 90 * ε ^ 2 )",
          comment="Utnyttelse D/t mot 90·ε²  (< 1 = OK)")

ws.heading("RAMMESPENNINGER  -  Peleveiledningen kap. 4.6")
ws.assign("σ.s.0 := f.0 * sqrt ( ρ.s * g.e * H * E.s )", unit="MPa",
          comment="Frontspenning støtbølge - formel (4-51):  σ0 = f0·√(g·h·ρ·E)")
ws.assign("σ.s.max := f.w * σ.s.0", unit="MPa",
          comment="Maksimal rammespenning - formel (4-52):  σmax = fw·σ0")

ws.heading("SPENNINGSKONTROLL  -  pelen skal ikke overrammes")
ws.assign("σ.dr := f.yd", unit="MPa",
          comment="Dim. dynamisk fasthet (avsnitt 7.6). Kontrollslag: kan settes 1,25·f.yk")
ws.check("Sjekk.spenning", "σ.s.max > σ.dr",
         naar_sann="OVERRAMMING - sigma.max over sigma.dr",
         naar_usann="OK - sigma.max under sigma.dr",
         comment="Krav:  σ.s.max ≤ σ.dr  (formel 4-52)")

ws.heading("MAKSIMAL FALLHØYDE  -  Peleveiledningen kap. 4.7")
ws.assign("h.max := σ.dr ^ 2 / ( ρ.s * g.e * E.s * ( f.0 * f.w ) ^ 2 )", unit="m",
          comment="Maks fallhøyde - formel (4-54):  hmax = σdr²/(ρ·g·E·(f0·fw)²)")
ws.check("Sjekk.fallhoyde", "H > h.max",
         naar_sann="H OVER h.max - REDUSER FALLHOEYDE",
         naar_usann="OK - H under h.max",
         comment="Krav:  H ≤ h.max  (4-54). Bør reduseres 10-15 % for sekundære strekkspenninger.")

ws.heading("BÆREEVNE PÅ BERG  -  Peleveiledningen formel (4-19)")
ws.assign("σ.tf := 150 * MPa", unit="MPa", comment="Bergets enaksiale trykkfasthet - PROSJEKTSPESIFIKK (50-300 MPa)")
ws.assign("N.s := 4.0",  comment="Bæreevnefaktor, pel kriterierammet i berg = 4,0 (avsnitt 4.2.4)")
ws.assign("γ.t := 1.1",  comment="Partialfaktor for motstand (avsnitt 1.10.11)")
ws.assign("ξ := 1.4",    comment="Korrelasjonsfaktor (avsnitt 1.10.6/1.10.9)")
ws.assign("q.b.d := σ.tf * N.s / ( γ.t * ξ )", unit="MPa",
          comment="Formel (4-19):  qb;d = σtf·Ns/(γt·ξ)")
ws.assign("R.b.d := q.b.d * A.spiss", unit="kN",
          comment="Dim. bæreevne på berg. Sammenlign med pelens Nc,Rd (kap. 1.11) - minste styrer.")

ws.heading("RAMMEKRITERIUM  -  KONTROLLSLAG  (Peleveiledningen kap. 4.2.4)")
ws.assign("R.c.d := 6100 * kN", unit="kN",
          comment="Pelens dim. bæreevne/last - PROSJEKTSPESIFIKK = min(R.b.d, Nc,Rd)")
ws.assign("F.krav := 1.25 * R.c.d", unit="kN",
          comment="Nødvendig kraft nedført på berg ved kontrollslag = 1,25·R.c.d  (4.2.4, ref [1.4])")
ws.assign("σ.krav := F.krav / A.s", unit="MPa",
          comment="Nødvendig støtbølgespenning for å oppnå F.krav:  σ = F.krav/A.s")
ws.assign("h.kontroll := ( σ.krav / ( f.0 * f.w ) ) ^ 2 / ( ρ.s * g.e * E.s )", unit="m",
          comment="Nødvendig kontrollslag-fallhøyde - formel (4-52) løst for fallhøyde h")
ws.assign("F.berg := σ.s.max * A.s", unit="kN",
          comment="Faktisk kraft nedført på berg ved fallhøyde H:  F = σ.s.max·A.s")
ws.check("Sjekk.kraft", "F.berg > F.krav",
         naar_sann="OK - kraft paa berg over 1.25 R.c.d",
         naar_usann="IKKE OK - oek fallhoeyde mot h.kontroll",
         comment="Krav:  F.berg ≥ F.krav. Ellers: øk fallhøyde mot h.kontroll.")

# ============================================================ APPENDIX (NYTT)
ws.spacer(20)
ws.heading("APPENDIX  -  NØDVENDIG LODDVEKT FOR LANG NOK STØTBØLGE")
ws.text("Frontspenningen σ0 (4-51) og σmax (4-52) er UAVHENGIG av loddets masse - de gir "
        "støtbølgens AMPLITUDE (toppspenning = ρ·c·v0, satt av fallhøyde + stål alene). "
        "Loddmassen styrer derimot støtbølgens LENGDE og varighet. For pel til berg må "
        "bølgen være lang nok til at spissrefleksjonen rekker å overlagre den innkommende "
        "bølgen og bygge kraften opp mot ~2× (Peleveiledningen 17.3.1: lang bølge = mindre "
        "tap fra demping ved spiss; et tungt lodd er å foretrekke).", height=92)
ws.text("Modell: stivt lodd mot (halvuendelig) stang gir kontaktkraft F(t) = z·v0·exp(-t/τ), "
        "med τ = M.lodd/z. Toppen z·v0 er masseuavhengig; τ (og dermed bølgelengden λ=c·τ) "
        "vokser proporsjonalt med M.lodd. Krav: bølgelengden bør dekke minst k.bølge "
        "pelelengder (k=1: bølgen når spiss; k=2: full rundtur topp→spiss→topp, anbefalt for berg).",
        height=78)

ws.heading("INPUT  -  BØLGELENGDEKRAV")
ws.assign("k.bølge := 2.0",
          comment="Krav til bølgelengde i antall pelelengder. 1 = bølgen når spiss (abs. min); 2 = full rundtur (anbefalt berg)")

ws.heading("PEL- OG BØLGEEGENSKAPER")
ws.assign("c.pel := sqrt ( E.s / ρ.s )",
          comment="Bølgeforplantningshastighet i pel:  c = √(E/ρ)  ≈ 5170 m/s for stål")
ws.assign("m.pel := ρ.s * A.s * L.pel", unit="kg",
          comment="Pelens egenmasse:  m.pel = ρ·A·L")
ws.assign("z.pel := ρ.s * c.pel * A.s",
          comment="Pelens akustiske impedans:  z = ρ·c·A = A·E/c  [kg/s]")
ws.assign("t.rundtur := 2 * L.pel / c.pel",
          comment="Støtbølgens rundturstid topp→spiss→topp:  2·L/c")

ws.heading("NØDVENDIG LODDVEKT")
ws.assign("M.lodd.min := k.bølge * m.pel", unit="kg",
          comment="Nødvendig loddmasse for bølgelengde ≥ k·L:  M = k·ρ·A·L = k·m.pel")
ws.assign("τ.min := M.lodd.min / z.pel",
          comment="Tilhørende kontakt-/pulsvarighet:  τ = M/z  (= k·t.rundtur/2)")
ws.assign("λ.min := c.pel * τ.min", unit="m",
          comment="Tilhørende romlig bølgelengde:  λ = c·τ = k·L.pel")
ws.assign("W.lodd.min := M.lodd.min * g.e", unit="kN",
          comment="Tilhørende loddtyngde (til sammenligning med riggdata)")

ws.heading("VALGT LODD  -  kontroll")
ws.assign("M.lodd := 9000 * kg", unit="kg",
          comment="Faktisk valgt rammelodd - INPUT (her 9000 kg = 9 tonn)")
ws.assign("τ.valgt := M.lodd / z.pel",
          comment="Pulsvarighet for valgt lodd:  τ = M.lodd/z")
ws.assign("λ.valgt := c.pel * τ.valgt", unit="m",
          comment="Bølgelengde for valgt lodd:  λ = c·τ")
ws.assign("n.dekning := λ.valgt / L.pel",
          comment="Antall pelelengder støtbølgen dekker (bør ≥ k.bølge)")
ws.check("Sjekk.loddvekt", "M.lodd >= M.lodd.min",
         naar_sann="OK - loddet gir lang nok stotbolge",
         naar_usann="FOR LETT - oek loddvekt mot M.lodd.min",
         comment="Krav:  M.lodd ≥ M.lodd.min")

ws.heading("OPPSUMMERING  -  KAPASITETER OG KRAV")
for varnavn, forklaring in [
    ("A.s",            "Pelens stålareal"),
    ("A.spiss",        "Spiss-/dubbareal mot berg"),
    ("σ.s.max",        "Maksimal rammespenning (4-52)"),
    ("σ.dr",           "Kapasitet: dim. dynamisk fasthet"),
    ("Sjekk.spenning", "KRAV: σ.s.max ≤ σ.dr"),
    ("h.max",          "Maks tillatt fallhøyde (4-54)"),
    ("Sjekk.fallhoyde","KRAV: H ≤ h.max"),
    ("h.kontroll",     "Nødvendig kontrollslag-fallhøyde"),
    ("R.b.d",          "Dim. bæreevne på berg (4-19)"),
    ("F.krav",         "Nødvendig kraft på berg = 1,25·R.c.d"),
    ("F.berg",         "Faktisk kraft på berg ved H"),
    ("Sjekk.kraft",    "KRAV: F.berg ≥ F.krav"),
    ("TUBE.KLASSE",    "KRAV: D/t ≤ 90·ε²"),
    ("m.pel",          "Pelens egenmasse"),
    ("M.lodd.min",     "Nødvendig loddmasse for bølgelengde ≥ k·L"),
    ("M.lodd",         "Valgt loddmasse"),
    ("n.dekning",      "Bølgelengde / pelelengde (bør ≥ k.bølge)"),
    ("Sjekk.loddvekt", "KRAV: M.lodd ≥ M.lodd.min"),
]:
    ws.show(varnavn, comment=forklaring)

ut = Path(__file__).resolve().parents[2] / "Rammekriterium Fjell - Loddvekt Appendix.sm"
ws.save(ut)
print("Skrev", ut)
