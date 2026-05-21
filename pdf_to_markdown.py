# -*- coding: utf-8 -*-
"""
pdf_to_markdown  -  trekker ut tekst fra en PDF til strukturert markdown.

Tallnummererte overskrifter ("4", "4.6", "4.6.1 Tittel") gjenkjennes med
regulaere uttrykk. Har PDF-en en innebygd innholdsfortegnelse, brukes den
til aa fastsette overskriftsnivaa og luke ut falske treff. Gjentakende
topp-/bunntekst fjernes automatisk (linjer som gaar igjen paa de fleste
sider, ogsaa naar bare et sidetall varierer).

Funksjons-API:

    from pdf_to_markdown import pdf_til_markdown, hent_kapittel

    pdf_til_markdown("rapport.pdf", "rapport.md")
    hent_kapittel("rapport.pdf", 4, "rapport_kap4.md")

Kommandolinje:

    python pdf_to_markdown.py rapport.pdf
    python pdf_to_markdown.py rapport.pdf -o rapport.md
    python pdf_to_markdown.py rapport.pdf --kapittel 4 -o kap4.md

Krever PyMuPDF:  pip install pymupdf
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

try:
    import fitz                                    # PyMuPDF
except ImportError:
    sys.exit("pdf_to_markdown krever PyMuPDF:  pip install pymupdf")

RE_NUMMER_ALENE  = re.compile(r"^\s*(\d+(?:\.\d+)*)\s*$")
RE_NUMMER_TITTEL = re.compile(r"^\s*(\d+(?:\.\d+)+)\s+(\S.*)$")
RE_TOC           = re.compile(r"^(\d+(?:\.\d+)*)\s*(.*)$")


# ----------------------------------------------------------- hjelpefunksjoner
def _toc_oppslag(doc):
    """nummerstreng -> (nivaa, tittel) fra PDF-ens innholdsfortegnelse."""
    oppslag = {}
    for nivaa, tittel, _side in doc.get_toc():
        m = RE_TOC.match(tittel.strip())
        if m:
            oppslag[m.group(1)] = (nivaa, m.group(2).strip())
    return oppslag


def _stoyformer(doc):
    """Normaliserte former for gjentakende topp-/bunntekst (sidetall -> '#')."""
    teller = Counter()
    for side in doc:
        linjer = [l.strip() for l in side.get_text().splitlines() if l.strip()]
        for l in linjer[:3] + linjer[-3:]:
            teller[re.sub(r"\d+", "#", l)] += 1
    terskel = max(4, doc.page_count * 0.25)
    return {form for form, n in teller.items() if n >= terskel}


def _normaliser(s):
    return re.sub(r"\s+", " ", s.strip().lower())


def _tittel_stemmer(funnet, toc_tittel):
    a, b = _normaliser(funnet), _normaliser(toc_tittel)
    if not a or not b:
        return False
    if "." in a:
        a = re.sub(r"[.\s]*\d*$", "", a)               # klipp prikkledere
    return a.startswith(b[:12]) or b.startswith(a[:12])


# ------------------------------------------------------------- kjernefunksjon
def _bygg_linjer(doc):
    """Returnerer (md_linjer, sidekart) - sidekart: liste av (sidenr, linjeindeks)."""
    toc = _toc_oppslag(doc)
    stoy = _stoyformer(doc)

    def er_stoy(linje):
        s = linje.strip()
        return bool(s) and re.sub(r"\d+", "#", s) in stoy

    md, sidekart = [], []
    for sidenr in range(doc.page_count):
        sidekart.append((sidenr, len(md)))
        raa = doc[sidenr].get_text().splitlines()
        i = 0
        while i < len(raa):
            linje = raa[i]

            # nummer aleine -> tittel paa neste ikke-stoy-linje
            m = RE_NUMMER_ALENE.match(linje)
            if m:
                num = m.group(1)
                j = i + 1
                while j < len(raa) and (not raa[j].strip() or er_stoy(raa[j])):
                    j += 1
                tittel = raa[j].strip() if j < len(raa) else ""
                if num in toc:
                    nivaa, toc_t = toc[num]
                    if _tittel_stemmer(tittel, toc_t):
                        md += ["", f"{'#' * min(nivaa, 6)} {num} {tittel}", ""]
                        i = j + 1
                        continue
                elif not toc and tittel and tittel[:1].isalpha():
                    nivaa = num.count(".") + 1          # uten TOC: utled nivaa
                    md += ["", f"{'#' * min(nivaa, 6)} {num} {tittel}", ""]
                    i = j + 1
                    continue

            # nummer + tittel paa samme linje
            m = RE_NUMMER_TITTEL.match(linje)
            if m:
                num, tittel = m.group(1), m.group(2).strip()
                if num in toc and _tittel_stemmer(tittel, toc[num][1]):
                    nivaa = toc[num][0]
                    md += ["", f"{'#' * min(nivaa, 6)} {num} {tittel}", ""]
                    i += 1
                    continue
                if not toc:
                    nivaa = num.count(".") + 1
                    md += ["", f"{'#' * min(nivaa, 6)} {num} {tittel}", ""]
                    i += 1
                    continue

            if not er_stoy(linje):
                md.append(linje.strip())
            i += 1
        md.append("")
    return md, sidekart


def pdf_til_markdown(pdf_sti, md_sti=None):
    """Konverterer hele PDF-en til markdown. Returnerer sti til .md-filen."""
    pdf_sti = Path(pdf_sti)
    md_sti = Path(md_sti) if md_sti else pdf_sti.with_suffix(".md")
    doc = fitz.open(pdf_sti)
    md, _ = _bygg_linjer(doc)
    md_sti.write_text(f"# {pdf_sti.stem}\n\n" + "\n".join(md), encoding="utf-8")
    doc.close()
    return str(md_sti)


def hent_kapittel(pdf_sti, kapittelnr, md_sti=None):
    """Skriver ut ett toppkapittel til egen markdown-fil."""
    pdf_sti = Path(pdf_sti)
    md_sti = Path(md_sti) if md_sti else pdf_sti.with_name(f"{pdf_sti.stem}_kap{kapittelnr}.md")
    doc = fitz.open(pdf_sti)

    start = slutt = None
    for nivaa, tittel, side in doc.get_toc():
        m = re.match(r"^(\d+)\b", tittel.strip())
        if nivaa == 1 and m:
            if m.group(1) == str(kapittelnr):
                start = side - 1
            elif start is not None and slutt is None:
                slutt = side - 1
                break
    if start is None:
        doc.close()
        raise ValueError(f"Fant ikke kapittel {kapittelnr} i innholdsfortegnelsen")
    if slutt is None:
        slutt = doc.page_count

    md, sidekart = _bygg_linjer(doc)
    si = next(idx for s, idx in sidekart if s == start)
    sj = next((idx for s, idx in sidekart if s == slutt), len(md))
    md_sti.write_text("\n".join(md[si:sj]), encoding="utf-8")
    doc.close()
    return str(md_sti)


def main(argv=None):
    p = argparse.ArgumentParser(description="PDF -> strukturert markdown")
    p.add_argument("pdf", help="inn-PDF")
    p.add_argument("-o", "--out", help="ut-markdown (valgfri; standard: samme navn .md)")
    p.add_argument("--kapittel", type=int, help="trekk ut kun ett toppkapittel")
    a = p.parse_args(argv)
    if a.kapittel is not None:
        print("Skrev", hent_kapittel(a.pdf, a.kapittel, a.out))
    else:
        print("Skrev", pdf_til_markdown(a.pdf, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
