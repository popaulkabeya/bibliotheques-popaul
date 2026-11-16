#!/usr/bin/env python3
"""
build-une-meme-lumiere-dessin-anime.py — Essai de dessin animé en papier découpé (théâtre d'ombres) pour le film de
5 minutes : la scène de la Règle d'or, 34,5 s, 1920 × 1080. Tout est dessiné ici : décor en feuilles, marionnettes
articulées, lampe. Seuls des gens ordinaires, sans visage, apparaissent ; aucune figure sacrée. La citation reste mot
pour mot, vérifiée contre le livre.

Usage : python3 scripts/build-une-meme-lumiere-dessin-anime.py [--images=2,7,11.5] [--sortie=chemin.mp4] [--remplacer]
        → docs/edition-amazon/kit-lancement/videos/dessin-anime/ (--images : planche de contrôle, sans vidéo ;
        un fichier existant n'est remplacé qu'avec --remplacer)
"""
import hashlib
import importlib.util
import math
import multiprocessing
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from montage_lumiere import caler_volume, charger, ecrire_wav, ffmpeg, version_legere
from papier_decoupe import (CHAPEAU, CHEVEUX, FOULARD, HAUT, LARG, MARGE, SS, cle, collines, courbe, fenetre_arquee, feuille,
                            lisse, marche, melange, membre, personne, rect)

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("videos", ROOT / "scripts" / "build-une-meme-lumiere-videos.py")
vid = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vid)
kdp = vid.kdp
SORTIE = ROOT / "docs" / "edition-amazon" / "kit-lancement" / "videos" / "dessin-anime"
CACHE = Path(tempfile.gettempdir()) / "uml-dessin-anime"

FPS, DUREE = 30, 34.5
SOL = 880
BORNE = (960, SOL - 195)  # sommet de la borne entre les deux voisins, où la lampe est posée
MAIN_A, MAIN_B, PRISE, PASSE, LEVEE = (945, 610), (975, 610), (960, BORNE[1] + 8), (965, 610), (1000, 480)
CHAUD = np.array((1, .72, .36), np.float32)
CITATION = "Ce qui t'est odieux à toi-même, ne le fais pas à ton prochain. Ceci est toute la loi, et le reste en est le commentaire"
COUPS_A, COUPS_B = (2.0, 3.4, 4.9, 6.3, 7.7), (2.7, 4.2, 5.6, 7.0, 8.5)  # paroles dures de chacun
VOISIN = dict(h=345, ourlet=.2, evase=.115, coiffe=CHAPEAU, tete=1., trous=7, bras=(.036, .028, .024))
VOISINE = dict(h=330, ourlet=.012, evase=.17, coiffe=FOULARD, tete=1., trous=11, bras=(.034, .036, .042))
ENFANT = dict(h=205, ourlet=.27, evase=.1, coiffe=CHEVEUX, tete=1.3, trous=0, bras=(.04, .032, .026))
RESSOURCES = None


# ─────────────────────────── marionnettes ───────────────────────────

def coup(t, instants):
    return max(lisse((t - c) / .14) * (1 - lisse((t - c - .18) / .5)) for c in instants)


def bras_dispute(x, sol, h, f, frappe, recul, calme):
    """Cibles des poignets : le bras proche pointe vers l'autre, le bras loin se lève quand l'autre attaque."""
    sx, sy = x, sol - .8 * h
    proche = melange((sx + f * .06 * h, sy + .3 * h), (sx + f * .34 * h, sy - .04 * h), frappe * (1 - calme))
    loin = melange((sx - f * .02 * h, sy + .305 * h), (sx + f * .12 * h, sy - .22 * h), recul * (1 - calme))
    return loin, proche


def borne(peindre):
    """La borne entre les deux voisins, et sa clôture qui s'éloigne vers le fond."""
    y = BORNE[1]
    peindre([(948, y + 10), (972, y + 10), (974, SOL + 8), (946, SOL + 8)])
    peindre([(938, y + 10), (982, y + 10), (977, y), (943, y)])
    for x, bas, haut, r in ((1006, SOL - 30, SOL - 150, 7), (1042, SOL - 52, SOL - 140, 5)):
        peindre([(x - r, haut), (x + r, haut), (x + r, bas), (x - r, bas)])
    for y0, y1, y2, r in ((SOL - 128, SOL - 128, SOL - 122, 3), (SOL - 66, SOL - 72, SOL - 78, 3)):
        peindre(membre((972, y0), (1006, y1), r, r - .5, 3))
        peindre(membre((1006, y1), (1042, y2), r - .5, r - 1, 3))


def lampe(peindre, x, y):
    peindre(courbe([(x - 9, y), (x - 7, y - 5), (x - 24, y - 12), (x - 16, y - 21), (x, y - 23), (x + 16, y - 21), (x + 30, y - 19),
                    (x + 20, y - 11), (x + 7, y - 5), (x + 9, y)], 4))


def scene(t, peindre):
    """Pose et dessine toute la distribution à l'instant t ; renvoie la base de la lampe."""
    vent = 3 * math.sin(.9 * t) + 2 * math.sin(2.3 * t)
    calme = lisse((t - 9.3) / 1.3)
    borne(peindre)

    # l'enfant arrive avec la lampe, la pose sur la borne, puis recule pour regarder
    h = ENFANT["h"]
    sol_e = SOL + 28
    if t <= 11.2:
        x, p0, p1, bob = marche(t, 3.0, 9.8, -80, 905, 28, .05 * h, 10, sol_e, h)
        f = 1
    else:
        x, p0, p1, bob = marche(t, 11.2, 13.0, 905, 700, 8, .05 * h, 10, sol_e, h)
        f = -1 if t < 13.0 else 1
    porte = (x + f * .24 * h, sol_e - .66 * h)
    repos = (x + f * .08 * h, sol_e - .4 * h)
    main = cle(t, (9.8, porte), (10.7, (BORNE[0], BORNE[1] + 8)), (11.1, repos)) if t < 11.2 else repos
    balance = (x - f * .05 * h + .04 * h * math.sin(t * 13) * (t < 9.8 or 11.2 < t < 13.0), sol_e - .42 * h)
    tete_e = cle(t, (0, 4), (9.8, 2), (10.7, -6), (13, -14))
    flexion = .018 * h * max(lisse((t - 2.8) / .2) * (1 - lisse((t - 9.8) / .3)), lisse((t - 11) / .2) * (1 - lisse((t - 13.0) / .3)))
    p_e = personne(peindre, ENFANT, x, sol_e, f, 3 if t < 13.0 else 2, tete_e, (balance, main), (p0, p1), bob + flexion, vent * .3)

    # le voisin
    h = VOISIN["h"]
    x, p0, p1, bob = marche(t, 12.4, 13.8, 775, 826, 2, .055 * h, 14, SOL, h) if t < 20 else marche(t, 27.2, 28., 826, 852, 2, .055 * h, 14, SOL, h)
    frappe, recul = coup(t, COUPS_A), coup(t, COUPS_B) * .8
    penche = cle(t, (0, 4), (11, 4), (15, 8), (27.6, 8), (28.4, 25), (29.2, 12), (30, 5)) + frappe * 11 * (1 - calme)
    tete = cle(t, (0, 4), (9.4, 4), (10.8, 10), (17.5, 12), (19.8, 6), (27.6, 8), (28.4, 12), (30, -6))
    loin, proche = bras_dispute(x, SOL, h, 1, frappe, recul, calme)
    repos = proche
    if t < 27:
        proche = melange(repos, MAIN_A, lisse((t - 17.6) / 2.2))
    else:
        proche = cle(t, (27, MAIN_A), (27.5, repos), (28.4, PRISE), (29.2, PASSE), (30, repos))
    p_a = personne(peindre, VOISIN, x, SOL, 1, penche, tete, (loin, proche), (p0, p1), bob, vent * .6)

    # la voisine
    h = VOISINE["h"]
    x = cle(t, (13, 1145), (14.5, 1089), (27.6, 1089), (28.5, 1065))
    frappe, recul = coup(t, COUPS_B), coup(t, COUPS_A) * .8
    penche = cle(t, (0, 5), (11, 5), (15, 8), (28.7, 6), (29.2, 7), (30.4, -3)) + frappe * 11 * (1 - calme)
    tete = cle(t, (0, 4), (9.4, 4), (10.8, 10), (18.2, 12), (19.8, 6), (29.2, 10), (30.4, -14))
    loin, proche = bras_dispute(x, SOL, h, -1, frappe, recul, calme)
    repos = proche
    if t < 27:
        proche = melange(repos, MAIN_B, lisse((t - 18.3) / 1.5))
    else:
        proche = cle(t, (27, MAIN_B), (27.6, repos), (28.7, repos), (29.2, PASSE), (30.4, LEVEE))
    glisse = 2.5 * math.sin((t - 13) * 14) if 13 < t < 14.5 or 27.6 < t < 28.5 else 0.
    p_b = personne(peindre, VOISINE, x, SOL, -1, penche, tete, (loin, proche), None, glisse, -vent)

    if t < 10.7:
        base = p_e[1]
    elif t < 28.4:
        base = (BORNE[0], BORNE[1] + 8)
    elif t < 29.2:
        base = p_a[1]
    else:
        base = p_b[1]
    base = (base[0], base[1] - 8)
    lampe(peindre, *base)
    return base


# ─────────────────────────── décor en feuilles de papier ───────────────────────────

def decor():
    """Le ciel et les feuilles, de la plus lointaine à la plus proche. Un village ordinaire, sans architecture religieuse."""
    rng = np.random.default_rng(23)
    y, x = np.mgrid[0:HAUT, 0:LARG].astype(np.float32)
    s = np.clip(y / 720, 0, 1)[..., None]
    ciel = np.array((8, 13, 34), np.float32) * (1 - s) + np.array((40, 56, 118), np.float32) * s
    ciel = ciel + np.array((58, 42, 14), np.float32) * (np.exp(-((x - 960) / 640) ** 2) * np.exp(-((y - 730) / 150) ** 2))[..., None]
    b = 745
    lointain = [collines(rng, b, 14), collines(rng, b - 34, 26)]
    for cx, w, h_ in ((150, 90, 34), (470, 70, 46), (650, 90, 42), (865, 70, 28), (1080, 80, 34), (1355, 130, 48), (1700, 100, 40)):
        lointain += [rect(cx - w / 2, b - h_, cx + w / 2, b + 60), [(cx - w / 2 - 8, b - h_), (cx, b - h_ - w * .28), (cx + w / 2 + 8, b - h_)]]
    moyen = [collines(rng, 802, 10)]
    petites = []
    for cx, w, h_, toit in ((90, 120, 70, 44), (330, 92, 56, 36), (520, 130, 62, 0), (1240, 110, 66, 40), (1400, 86, 48, 0), (1650, 140, 72, 48)):
        moyen.append(rect(cx - w / 2, 806 - h_, cx + w / 2, 830))
        if toit:
            moyen.append([(cx - w / 2 - 10, 806 - h_), (cx, 806 - h_ - toit), (cx + w / 2 + 10, 806 - h_)])
        petites.append(fenetre_arquee(cx - 8, 806 - h_ + 16, 14, 22))
    moyen += [rect(466, 700, 474, 815), courbe([(400, 700), (430, 640), (480, 622), (535, 650), (540, 705), (480, 730)]),  # arbre
              courbe([(616, 815), (608, 740), (600, 660), (610, 660), (622, 740), (628, 815)], 3)]  # tronc du palmier
    for ang in (-160, -125, -90, -55, -20, 15, 195):
        moyen.append(membre((605, 660), (605 + 74 * math.cos(math.radians(ang)), 660 + 46 * math.sin(math.radians(ang)) + 14), 6, 1, 3))
    proche = [collines(rng, SOL - 6, 5),
              rect(40, SOL - 300, 430, SOL + 10), [(10, SOL - 300), (235, SOL - 430), (460, SOL - 300)], rect(320, SOL - 420, 362, SOL - 330),
              rect(1490, SOL - 290, 1880, SOL + 10), rect(1475, SOL - 305, 1895, SOL - 288), rect(1555, SOL - 330, 1640, SOL - 300),
              rect(1336, SOL - 200, 1352, SOL + 6), courbe([(1262, SOL - 215), (1290, SOL - 300), (1350, SOL - 335), (1420, SOL - 300), (1438, SOL - 210), (1375, SOL - 170), (1300, SOL - 172)]),
              courbe([(545, SOL + 2), (528, SOL - 34), (540, SOL - 62), (574, SOL - 62), (586, SOL - 34), (570, SOL + 2)], 4), rect(548, SOL - 70, 566, SOL - 58)]
    lumieres = [fenetre_arquee(205, SOL - 225, 62, 96), fenetre_arquee(1660, SOL - 215, 60, 92), rect(90, SOL - 205, 150, SOL - 130)]
    devant = []
    for cx, cote in ((230, 1), (1690, -1)):  # une butte d'herbes à chaque coin, tout près de la caméra
        devant.append(courbe([(cx - cote * 110, 1080), (cx, 968), (cx + cote * 150, 978), (cx + cote * 280, 1012), (cx + cote * 320, 1080)], 5))
        for _ in range(30):
            pied, haut_b, lean = cx + cote * rng.uniform(-30, 290), rng.uniform(44, 150), rng.uniform(-46, 62)
            haut_b *= 1 - .0018 * abs(pied - cx)
            devant.append([(pied - 6, 1050), (pied + 6, 1050), (pied + lean * .5 + 3, 968 - haut_b * .55), (pied + lean, 968 - haut_b), (pied + lean * .5 - 3, 968 - haut_b * .55)])
    fond = [(feuille(lointain, (24, 34, 76), rng, ombre=.3), .25), (feuille(moyen, (13, 20, 48), rng, petites, ombre=.45), .55),
            (feuille(proche, (10, 15, 38), rng, lumieres), 1.)]
    return ciel, fond, feuille(devant, (3, 5, 13), rng)


def poser_feuille(image, f, z, pan, p):
    zp = 1 + (z - 1) * p
    t = f.transform((LARG, HAUT), Image.AFFINE, (1 / zp, 0, 960 + MARGE - (960 + pan * p) / zp, 0, 1 / zp, 690 + MARGE - 690 / zp), Image.BILINEAR)
    pm = np.frombuffer(t.tobytes(), np.uint8).reshape(HAUT, LARG, 4).astype(np.float32)
    return pm[..., :3] + image * (1 - pm[..., 3:] / 255)


# ─────────────────────────── textes (rendus par Chrome, comme les capsules) ───────────────────────────

CSS = """
html, body { margin: 0; width: 1920px; height: 1080px; background: transparent; overflow: hidden; }
.l { position: absolute; left: 0; right: 0; text-align: center; white-space: nowrap; color: #f8efd8; font-family: 'EB Garamond', serif;
  font-style: italic; font-weight: 500; font-size: 66px; text-shadow: 0 2px 22px rgba(5,10,25,.9), 0 0 6px rgba(5,10,25,.55); }
.l .or { color: #f1d58e; } .l .cr { opacity: .55; }
.src { font-style: normal; font-weight: 400; font-size: 38px; color: #dcc99a; }
.reponses { color: #f1d58e; font-size: 60px; }
.titre { font-family: 'Cormorant Garamond', serif; font-style: normal; font-weight: 600; font-size: 96px; letter-spacing: .08em; text-transform: uppercase; }
.sym { font-family: 'Noto Sans Symbols', 'Noto Sans Symbols 2', 'Noto Serif Devanagari', serif; }
.cercle { position: absolute; top: 92px; width: 128px; height: 128px; border-radius: 50%; border: 3px solid #d9b766; background: rgba(11,21,48,.72);
  display: flex; align-items: center; justify-content: center; font-size: 62px; color: #f1d58e; box-shadow: 0 0 44px rgba(255,214,140,.32); }
"""


def texte(corps):
    page = f"<!doctype html><html lang='fr'><head><meta charset='utf-8'><style>{kdp.css_polices()}{CSS}</style></head><body>{corps}</body></html>"
    nom = hashlib.md5(page.encode()).hexdigest()[:16]
    png = CACHE / f"{nom}.png"
    if not png.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        src = CACHE / f"{nom}.html"
        src.write_text(page, encoding="utf-8")
        try:
            subprocess.run([kdp.CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--default-background-color=00000000", f"--window-size={LARG},{HAUT}", "--virtual-time-budget=15000",
                            f"--screenshot={png}", src.as_uri()], check=True, capture_output=True)
        except (OSError, subprocess.CalledProcessError) as erreur:
            sys.exit(f"Chrome n'a pas pu rendre un texte ({kdp.CHROME}) : {erreur}")
    couche = charger(png)
    if couche is None:
        png.unlink()
        sys.exit(f"Couche de texte vide : {corps}")
    return couche


def textes():
    if CITATION not in (ROOT / "Une-Meme-Lumiere-Cinq-Religions-FR.md").read_text(encoding="utf-8"):
        sys.exit("Citation infidèle au livre")
    en = vid.v.en_html
    lignes = [f'<div class="l" style="top:56px">{en("« Ce qui t" + chr(39) + "est odieux à toi-même,")}</div>',
              '<div class="l" style="top:140px"><span class="or">ne le fais pas</span> à ton prochain.</div>',
              f'<div class="l" style="top:224px">{en("Ceci est toute la loi, et le reste en est le commentaire »")} <span class="cr">[…]</span></div>',
              '<div class="l src" style="top:322px">Talmud de Babylone, Shabbat 31a (Hillel)</div>']
    symboles = [f'<div class="cercle sym" style="left:{960 + (k - 2) * 170 - 67}px">{g}</div>' for k, g in enumerate(kdp.SYMBOLES.values())]
    return {"citation": [texte(x) for x in lignes], "symboles": [texte(x) for x in symboles],
            "reponses": texte('<div class="l reponses" style="top:250px">Rapprocher n&#39;est pas confondre.</div>'),
            "titre": texte(f'<div class="l titre" style="top:120px">{kdp.TITRE}</div>')}


def poser(image, couche, a=1., dy=0):
    if a <= 0:
        return
    y, x, z = couche
    zone = image[y + dy:y + dy + z.shape[0], x:x + z.shape[1]]
    zone[:] = z[..., :3] * a + zone * (1 - z[..., 3:] * a / 255)


def poser_echelle(image, couche, cx, cy, s, a):
    z = couche[2]
    im = Image.frombytes("RGBa", (z.shape[1], z.shape[0]), np.clip(z, 0, 255).astype(np.uint8).tobytes())
    im = im.resize((max(1, round(z.shape[1] * s)), max(1, round(z.shape[0] * s))), Image.BICUBIC)
    poser(image, (int(cy - im.height / 2), int(cx - im.width / 2), np.frombuffer(im.tobytes(), np.uint8).reshape(im.height, im.width, 4).astype(np.float32)), a)


def ajouter(image, patch, cx, cy):
    """Ajoute une lumière (patch h × l × 3) centrée en (cx, cy), coupée aux bords de l'image."""
    h, w = patch.shape[:2]
    y0, x0 = int(cy - h / 2), int(cx - w / 2)
    a, b, c, d = max(0, y0), min(HAUT, y0 + h), max(0, x0), min(LARG, x0 + w)
    if a < b and c < d:
        image[a:b, c:d] += patch[a - y0:b - y0, c - x0:d - x0]


def flamme(t, taille):
    """La flamme, qui tremble : extérieur orangé, cœur presque blanc."""
    n, e = 96, 3
    im = Image.new("RGB", (n * e, n * e))
    d = ImageDraw.Draw(im)
    bout = .12 * math.sin(9 * t) + .07 * math.sin(21 * t + 1)
    long_ = 1.25 + .1 * math.sin(13 * t)
    for k, couleur in ((1., (255, 150, 44)), (.58, (255, 238, 186))):
        pts = courbe([(-.34, 0), (-.42, -.38), (bout, -long_), (.42, -.38), (.34, 0), (0, .16)], 6)
        d.polygon([((48 + x * taille * k) * e, (70 + (y + .1 * (1 - k)) * taille * k) * e) for x, y in pts], fill=couleur)
    return np.asarray(im.reduce(e), np.float32)


# ─────────────────────────── composition d'une image ───────────────────────────

def ressources():
    rng = np.random.default_rng(5)
    ciel, fond, devant = decor()
    yy, xx = np.mgrid[0:HAUT // 4, 0:LARG // 4].astype(np.float32) * 4
    y, x = np.mgrid[0:HAUT, 0:LARG].astype(np.float32)
    vignette = 1 - .42 * np.clip(np.hypot((x - 960) / 1150, (y - 560) / 720), 0, 1.3) ** 2.6
    motif = np.mgrid[-160:160, -160:160].astype(np.float32)
    halo = lambda r: np.exp(-(motif[0] ** 2 + motif[1] ** 2) / r ** 2)[..., None]
    eclats = []
    for c in COUPS_A + COUPS_B:
        for _ in range(3):
            eclats.append((c + rng.uniform(.06, .24), rng.uniform(885, 1035), rng.uniform(548, 612), rng.uniform(-22, 22), rng.uniform(8, 30),
                           rng.uniform(0, 6), rng.uniform(-2.5, 2.5), rng.uniform(9, 20)))
    return dict(ciel=ciel, fond=fond, devant=devant, xx=xx, yy=yy, vignette=vignette[..., None], textes=textes(), eclats=eclats,
                halo1=halo(24), halo2=halo(70), grain=rng.normal(0, 1.5, (HAUT, LARG, 1)).astype(np.float32),
                etoiles=(rng.integers(0, 640, 170), rng.integers(0, LARG, 170), rng.uniform(25, 95, 170), rng.uniform(.6, 2.6, 170), rng.uniform(0, 6, 170)),
                poussieres=(rng.normal(960, 210, 70), rng.uniform(12, 34, 70), rng.uniform(0, 400, 70), rng.uniform(0, 6, 70), rng.uniform(.6, 1.5, 70)),
                rng=rng)


def image_a(t, r):
    z, pan = 1.2 + .05 * t / DUREE, 30 * (1 - 2 * t / DUREE)
    vue = lambda x, y: (960 + (x - 960) * z + pan, 690 + (y - 690) * z)
    image = r["ciel"].copy()
    ey, ex, eb, ew, ep = r["etoiles"]
    image[ey, ex] += (eb * (.65 + .35 * np.sin(ew * t + ep)))[..., None].astype(np.float32)
    for f, p in r["fond"]:
        image = poser_feuille(image, f, z, pan, p)

    masque = Image.new("L", (LARG * SS, HAUT * SS), 0)
    d = ImageDraw.Draw(masque)

    def peindre(pts, v=255):
        d.polygon([(vue(x, y)[0] * SS, vue(x, y)[1] * SS) for x, y in pts], fill=v)
    base = scene(t, peindre)
    lx, ly = vue(base[0], base[1] - 30)
    m = np.asarray(masque.reduce(SS), np.float32)[..., None] / 255

    # la lumière de la lampe : froide nuit d'abord, puis elle réchauffe tout une fois posée
    e = cle(t, (0, .55), (10.5, .55), (11.4, 1.25), (12.6, 1.), (29.5, 1.), (30.6, 1.2))
    e *= 1 + .05 * math.sin(11 * t) + .035 * math.sin(23 * t + 1.3)
    froid = cle(t, (10.3, 1.), (12.6, 0.))
    dx, dy = r["xx"] - lx, r["yy"] - ly
    rr, th = np.hypot(dx, dy), np.arctan2(dy, dx)
    grand = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((LARG, HAUT), Image.BILINEAR), np.float32)[..., None]
    lueur = grand(e * np.exp(-(rr / (250 + 170 * e)) ** 2))
    rayons = grand(cle(t, (10.5, 0.), (11.6, 1.)) * e * ((.5 + .5 * np.cos(17 * th + .22 * t)) ** 8 + .6 * (.5 + .5 * np.cos(11 * th - .15 * t)) ** 12)
                   * np.exp(-rr / 560) * np.clip(rr / 60, 0, 1))
    portee = grand(np.exp(-rr / 400))
    image = image * (1 - froid * (1 - np.array((.6, .68, .92), np.float32)))
    image = image * (1 + 1.1 * lueur * CHAUD) + (lueur * .035 + rayons * .12) * 255 * CHAUD

    # les silhouettes, et leur bord éclairé du côté de la lampe
    teinte = np.array((5, 7, 18), np.float32) + lueur * np.array((48, 32, 13), np.float32)
    image = image * (1 - m) + teinte * m
    a = m[..., 0]
    cote = np.where(np.arange(LARG) < lx, a - np.roll(a, -3, axis=1), a - np.roll(a, 3, axis=1))
    haut_bas = np.where(np.arange(HAUT)[:, None] < ly, a - np.roll(a, -3, axis=0), a - np.roll(a, 3, axis=0))
    bord = np.clip(np.maximum(cote, .8 * haut_bas), 0, 1)[..., None]
    image = image + bord * portee * e * np.array((255, 186, 100), np.float32) * .9

    image = poser_feuille(image, r["devant"], z, pan, 1.35)
    ajouter(image, flamme(t, 30 * z), lx, ly + 6 * z - 22)
    ajouter(image, r["halo1"] * e * np.array((255, 196, 112), np.float32) * .42, lx, ly)
    ajouter(image, r["halo2"] * e * np.array((255, 170, 80), np.float32) * .12, lx, ly)

    if t < 10.2:  # les paroles dures : des fragments de papier ternes qui se défont entre les deux, sans viser personne
        im = Image.new("L", (LARG * SS, HAUT * SS), 0)
        d2 = ImageDraw.Draw(im)
        for c, x0, y0, vx, vy, ang, tourne, taille in r["eclats"]:
            age = t - c
            if 0 < age < 1.3:
                x1, y1 = vue(x0 + vx * age, y0 + vy * age + 34 * age * age)
                an, reste = ang + tourne * age, taille * (1 - .6 * age / 1.3)
                pts = [(x1 + reste * math.cos(an + k), y1 + reste * math.sin(an + k)) for k in (0, 2.85, 3.43)]
                d2.polygon([(x * SS, y * SS) for x, y in pts], fill=int(255 * (1 - lisse((age - .5) / .8))))
        s = np.asarray(im.reduce(SS), np.float32)[..., None] / 255
        image = image * (1 - s) + np.array((104, 82, 84), np.float32) * s

    if t > 10.8:  # poussières d'or qui montent dans la lumière
        im = Image.new("L", (LARG, HAUT), 0)
        d2 = ImageDraw.Draw(im)
        px, pv, pd, pp, pr = r["poussieres"]
        for k in range(px.size):
            haut_p = (t * pv[k] + pd[k]) % 400
            x1, y1 = vue(px[k] + 16 * math.sin(.7 * t + pp[k]), BORNE[1] + 110 - haut_p)
            d2.ellipse((x1 - pr[k], y1 - pr[k], x1 + pr[k], y1 + pr[k]), fill=int(230 * math.sin(math.pi * haut_p / 400)))
        image = image + np.asarray(im, np.float32)[..., None] * lisse((t - 10.8) / 1.5) * CHAUD * .6

    image = image * r["vignette"]

    # la citation, les cinq symboles, le titre
    tx = r["textes"]
    fin_c = 1 - lisse((t - 20.7) / .4)
    for couche, debut in zip(tx["citation"], (12.3, 13.6, 15.0, 16.6)):
        v = lisse((t - debut) / .55)
        poser(image, couche, v * fin_c, int(10 * (1 - v)))
    fin_s = 1 - lisse((t - 26.4) / .5)
    for k, couche in enumerate(tx["symboles"]):
        p = (t - 21.2 - k * .5) / .7
        if p >= 1:
            poser(image, couche, fin_s)
        elif p > 0:
            q = lisse(p)
            cy, cx = couche[0] + couche[2].shape[0] / 2, couche[1] + couche[2].shape[1] / 2
            x1 = (1 - q) ** 2 * lx + 2 * q * (1 - q) * (lx + (cx - lx) * .25) + q * q * cx
            y1 = (1 - q) ** 2 * ly + 2 * q * (1 - q) * (ly - 260) + q * q * cy
            ajouter(image, r["halo1"] * np.array((255, 196, 112), np.float32) * .7 * (1 - q), x1, y1)
            poser_echelle(image, couche, x1, y1, .35 + .65 * q, min(1., p / .15))
    poser(image, tx["reponses"], lisse((t - 24.0) / .5) * fin_s)
    v = lisse((t - 30.4) / .7)
    poser(image, tx["titre"], v, int(10 * (1 - v)))

    image = image * min(lisse(t / .9), 1 - lisse((t - DUREE + .9) / .9))
    image = image + np.roll(r["grain"], (int(t * FPS * 137) % HAUT, int(t * FPS * 311) % LARG), axis=(0, 1))
    return np.clip(image, 0, 255).astype(np.uint8)


# ─────────────────────────── son et sortie ───────────────────────────

def son(chemin):
    """La nappe des capsules, plus discrète pendant la dispute ; un souffle quand la lampe se pose, puis aux symboles et au titre."""
    vid.nappe(chemin, DUREE, instants=(10.9, 21.4, 30.4))
    with wave.open(str(chemin)) as f:
        sr = f.getframerate()
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2).T / 32767
    t = np.arange(x.shape[1]) / sr
    x = x * (.42 + .58 * np.clip((t - 9.8) / 2.2, 0, 1)) * np.clip((DUREE - t) / 1.5, 0, 1)
    ecrire_wav(chemin, caler_volume(chemin, x, sr), sr)


def une_image(k):
    return image_a(k / FPS, RESSOURCES).tobytes()


def main():
    global RESSOURCES
    remplacer = "--remplacer" in sys.argv
    choisi = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--sortie=")), None)
    film = Path(choisi) if choisi else SORTIE / "essai-regle-d-or.mp4"
    legere = film.parent / "whatsapp" / film.name
    controle = re.search(r"--images=([\d.,]+)", " ".join(sys.argv[1:]))
    if not controle and not remplacer and (film.exists() or legere.exists()):
        sys.exit(f"{film} existe déjà : choisissez --sortie=… ou ajoutez --remplacer")
    r = RESSOURCES = ressources()
    if controle:
        vues = [Image.fromarray(image_a(float(a), r)).resize((640, 360), Image.LANCZOS) for a in controle.group(1).split(",")]
        n = 3
        planche = Image.new("RGB", (640 * n, 360 * math.ceil(len(vues) / n)))
        for k, im in enumerate(vues):
            planche.paste(im, (640 * (k % n), 360 * (k // n)))
        chemin = CACHE / "planche.png"
        planche.save(chemin)
        print(chemin)
        return
    film.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="uml-dessin-") as tmp:
        musique = Path(tmp) / "son.wav"
        son(musique)
        ecrit = subprocess.Popen([ffmpeg(), "-y" if remplacer else "-n", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LARG}x{HAUT}", "-r", str(FPS),
                                  "-i", "-", "-i", str(musique), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                                  "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(film)],
                                 stdin=subprocess.PIPE)
        with multiprocessing.get_context("fork").Pool(8) as atelier:
            for octets in atelier.imap(une_image, range(int(DUREE * FPS)), chunksize=8):
                ecrit.stdin.write(octets)
        ecrit.stdin.close()
        if ecrit.wait():
            sys.exit("ffmpeg a échoué")
    version_legere(film, legere, largeur=1280)
    print(film, f"— {DUREE:.1f} s")


if __name__ == "__main__":
    main()
