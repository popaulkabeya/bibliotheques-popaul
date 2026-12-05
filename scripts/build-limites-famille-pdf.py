#!/usr/bin/env python3
"""Construit les fascicules PDF « Trois Jours en Famille pour Briser les Limites »
(FR et EN) en réutilisant la mise en page de build-briser-limites-pdf.py
(A4, papier crème, couverture pleine page, sommaire paginé, numéros de page).

Usage : python3 scripts/build-limites-famille-pdf.py [--lang=fr|en|all]
"""
import argparse
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "Trois-Jours-en-Famille-pour-Briser-les-Limites"

EDITIONS = {
    "fr": {
        "stem": "Trois-Jours-en-Famille-pour-Briser-les-Limites-FR",
        "title": "Trois Jours en Famille pour Briser les Limites",
        "sub1": "Matin, midi et soir — trois jours de suite",
        "sub2": "Pour toute la famille, les enfants compris",
        "toc": [
            ("Avant de commencer", "1. Avant de commencer"),
            ("Jour premier — Nommer ce qui bloque et demander plus d'espace", "2. Jour premier"),
            ("Jour deuxième — Les portes ouvertes et les années rendues", "3. Jour deuxième"),
            ("Jour troisième — Monter, prendre sa place et dire merci", "4. Jour troisième"),
            ("Sources", "5. Sources"),
        ],
    },
    "en": {
        "stem": "Three-Days-of-Family-Prayer-to-Break-the-Limits-EN",
        "title": "Three Days of Family Prayer to Break the Limits",
        "sub1": "Morning, midday and evening — three days in a row",
        "sub2": "For the whole family, children included",
        "toc": [
            ("Before you begin", "1. Before you begin"),
            ("Day One — Naming what blocks and asking for more room", "2. Day One"),
            ("Day Two — Open doors and the years restored", "3. Day Two"),
            ("Day Three — Rising, taking one's place and giving thanks", "4. Day Three"),
            ("Sources", "5. Sources"),
        ],
        "toc_heading": "Contents",
    },
}

spec = importlib.util.spec_from_file_location(
    "build_briser_limites_pdf", Path(__file__).parent / "build-briser-limites-pdf.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


_sommaire_html = base.sommaire_html


def build(lang):
    ed = EDITIONS[lang]
    base.SRC = BOOK / f"{ed['stem']}.md"
    base.TITLE = ed["title"]
    base.SUB1 = ed["sub1"]
    base.SUB2 = ed["sub2"]
    base.TOC = ed["toc"]
    heading = ed.get("toc_heading", "Sommaire")
    base.sommaire_html = lambda numbers=None: _sommaire_html(numbers).replace(
        ">Sommaire</h1>", f">{heading}</h1>")
    base.build(BOOK / f"{ed['stem']}.pdf")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lang", default="all", choices=["fr", "en", "all"])
    a = ap.parse_args()
    for lang in EDITIONS if a.lang == "all" else [a.lang]:
        build(lang)


if __name__ == "__main__":
    main()
