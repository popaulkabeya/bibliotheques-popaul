"""
papier_decoupe.py — Outils du dessin animé en papier découpé : points-clés, contours, marionnettes articulées vues de
profil, feuilles de décor avec grain, arête claire et ombre portée.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

LARG, HAUT = 1920, 1080
SS, MARGE = 2, 90  # suréchantillonnage des marionnettes ; marge des feuilles pour le mouvement de caméra


def lisse(x):
    x = min(1., max(0., x))
    return x * x * (3 - 2 * x)


def cle(t, *points):
    """Valeur à l'instant t entre des points-clés (temps, valeur), un nombre ou un couple, avec départ et arrivée doux."""
    if t <= points[0][0]:
        return points[0][1]
    for (a, va), (b, vb) in zip(points, points[1:]):
        if t <= b:
            p = lisse((t - a) / (b - a))
            if isinstance(va, tuple):
                return tuple(x + (y - x) * p for x, y in zip(va, vb))
            return va + (vb - va) * p
    return points[-1][1]


def melange(a, b, s):
    return (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)


def membre(a, b, ra, rb, n=7):
    """Contour d'un membre effilé de a à b."""
    th = math.atan2(b[1] - a[1], b[0] - a[0])
    pts = [(a[0] + ra * math.cos(th + math.pi / 2 + math.pi * k / n), a[1] + ra * math.sin(th + math.pi / 2 + math.pi * k / n))
           for k in range(n + 1)]
    return pts + [(b[0] + rb * math.cos(th - math.pi / 2 + math.pi * k / n), b[1] + rb * math.sin(th - math.pi / 2 + math.pi * k / n))
                  for k in range(n + 1)]


def courbe(pts, n=6):
    """Contour fermé lissé (Catmull-Rom) : le coup de ciseaux arrondi du papier découpé."""
    sortie = []
    for i in range(len(pts)):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % len(pts)], pts[(i + 2) % len(pts)]
        for k in range(n):
            s = k / n
            sortie.append(tuple(.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3)
                                for a, b, c, d in zip(p0, p1, p2, p3)))
    return sortie


def articulation(a, b, l1, l2, pli):
    """Coude ou genou entre a et b, et b ramené à portée. pli choisit le côté de la pliure."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    if d > (l1 + l2) * .999:
        k = (l1 + l2) * .999 / d
        b, dx, dy, d = (a[0] + dx * k, a[1] + dy * k), dx * k, dy * k, d * k
    m = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0., l1 * l1 - m * m))
    return (a[0] + dx / d * m - dy / d * h * pli, a[1] + dy / d * m + dx / d * h * pli), b


def marche(t, t0, t1, x0, x1, n, ecart, lever, sol, h):
    """n pas de x0 à x1 entre t0 et t1, pieds posés sans glisser. Renvoie (x des hanches, pied, pied, balancement)."""
    p = min(1., max(0., (t - t0) / (t1 - t0)))
    foulee, pos = 2 * (x1 - x0) / n, p * n
    k = int(min(pos, n - 1e-9))
    s = lisse(pos - k)
    pied0 = (x0 - ecart + foulee * ((k + 1) // 2 + (s if k % 2 == 0 else 0)), sol - (lever * math.sin(math.pi * s) if k % 2 == 0 and 0 < p < 1 else 0))
    pied1 = (x0 + ecart + foulee * (k // 2 + (s if k % 2 == 1 else 0)), sol - (lever * math.sin(math.pi * s) if k % 2 == 1 and 0 < p < 1 else 0))
    return x0 + (x1 - x0) * p, pied0, pied1, (.012 * h * math.cos(2 * math.pi * pos) if 0 < p < 1 else 0.)


TETE = [(0, .075), (.055, .055), (.072, .018), (.088, -.006), (.068, -.02), (.066, -.04), (.05, -.068), (.015, -.072),
        (-.03, -.045), (-.072, -.005), (-.06, .05)]
CHAPEAU = [[(-.115, .04), (-.05, .062), (.06, .058), (.104, .044), (.06, .034), (-.06, .032)],
           [(-.062, .04), (-.052, .115), (0, .13), (.05, .112), (.06, .04)]]
FOULARD = [[(-.082, -.015), (-.108, .045), (-.07, .112), (0, .135), (.062, .1), (.08, .045), (.005, .045), (-.045, -.005)],
           [(-.09, .09), (-.14, .105), (-.158, .062), (-.122, .028), (-.085, .04)]]
CHEVEUX = [[(-.078, .01), (-.092, .06), (-.052, .1), (0, .112), (.048, .1), (.075, .058), (.02, .05), (-.04, .025)]]


def personne(peindre, st, x, sol, f, penche, tete, mains, pieds=None, bob=0., vent=0.):
    """Dessine une marionnette vue de profil. x : aplomb des hanches ; mains et pieds : cibles dans la scène.
    Renvoie la position réelle des poignets."""
    h, th = st["h"], math.radians(penche)
    hanche = (x, sol - .515 * h + bob)

    def buste(u, v):
        return (hanche[0] + h * f * (u * math.sin(th) + v * math.cos(th)), hanche[1] + h * (-u * math.cos(th) + v * math.sin(th)))
    for p in pieds or ():
        genou, cheville = articulation(hanche, (p[0], p[1] - .03 * h), .25 * h, .25 * h, -f)
        peindre(membre(hanche, genou, .05 * h, .034 * h))
        peindre(membre(genou, cheville, .034 * h, .02 * h))
        peindre(membre(cheville, (cheville[0] + f * .065 * h, cheville[1] + .015 * h), .022 * h, .012 * h))
    y_o, e = sol - st["ourlet"] * h, st["evase"] * h
    peindre(courbe([buste(.335, 0), buste(.3, .05), buste(.2, .072), buste(.04, .06), (x + f * e + vent, y_o),
                    (x + vent * .5, y_o + .012 * h), (x - f * e + vent * 1.4, y_o), buste(.04, -.06), buste(.2, -.07), buste(.3, -.05)]))
    for i in range(st["trous"]):  # dentelle découpée au bas du vêtement : la lumière passe au travers
        s, r = (i + .5) / st["trous"], .011 * h
        cx, cy = x + f * e * .92 * (2 * s - 1) + vent * (1 - .5 * s), y_o - .04 * h
        peindre([(cx, cy - r * 1.3), (cx + r, cy), (cx, cy + r * 1.3), (cx - r, cy)], 0)
    t_ = st["tete"]
    c, al = buste(.335 + .068 * t_, .008), math.radians(penche + tete)

    def dans_tete(pts):
        return [(c[0] + f * h * t_ * (a * math.cos(al) + b * math.sin(al)), c[1] - h * t_ * (-a * math.sin(al) + b * math.cos(al))) for a, b in pts]
    peindre(membre(buste(.3, 0), c, .03 * h, .025 * h))
    peindre(courbe(dans_tete(TETE)))
    for forme in st["coiffe"]:
        peindre(courbe(dans_tete(forme), 4))
    poignets = []
    for k, cible in enumerate(mains):
        epaule = buste(.29, (-.018, .018)[k])
        coude, poignet = articulation(epaule, cible, .16 * h, .15 * h, f)
        r0, r1, r2 = (a * h for a in st["bras"])
        peindre(membre(epaule, coude, r0, r1))
        peindre(membre(coude, poignet, r1, r2))
        dx, dy = poignet[0] - coude[0], poignet[1] - coude[1]
        n = math.hypot(dx, dy) or 1.
        peindre(membre(poignet, (poignet[0] + dx / n * .055 * h, poignet[1] + dy / n * .055 * h), .022 * h, .015 * h))
        poignets.append(poignet)
    return poignets


def decoupe(pts, rng, pas=16, ampl=.9):
    """Bord légèrement irrégulier : le papier a été coupé à la main."""
    sortie = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(math.hypot(xb - xa, yb - ya) / pas))
        for k in range(n):
            s = k / n
            sortie.append((xa + (xb - xa) * s + rng.normal(0, ampl), ya + (yb - ya) * s + rng.normal(0, ampl)))
    return sortie


def feuille(formes, couleur, rng, fenetres=(), ombre=.55):
    """Une feuille : contours → image RGBa prémultipliée, avec grain du papier, arête claire et ombre portée."""
    w, h = LARG + 2 * MARGE, HAUT + 2 * MARGE

    def trace(liste):
        im = Image.new("L", (w * SS, h * SS), 0)
        d = ImageDraw.Draw(im)
        for pts in liste:
            d.polygon([((x + MARGE) * SS, (y + MARGE) * SS) for x, y in decoupe(pts, rng)], fill=255)
        return im.reduce(SS)
    im = trace(formes)
    m = np.asarray(im, np.float32) / 255
    grain = np.asarray(Image.fromarray(rng.normal(1, .035, (h // 3 + 1, w // 3 + 1)).astype(np.float32)).resize((w, h), Image.BICUBIC), np.float32)
    arete = np.clip(m - np.roll(m, 3, axis=0), 0, 1)
    rgb = np.array(couleur, np.float32) * (grain * (1 + .35 * arete) * m)[..., None]
    portee = np.roll(np.asarray(im.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255, (7, 4), axis=(0, 1))
    a = m + (1 - m) * portee * ombre
    if fenetres:
        f_im = trace(fenetres)
        f = np.asarray(f_im, np.float32) / 255
        halo = np.asarray(f_im.filter(ImageFilter.GaussianBlur(20)), np.float32) / 255
        chaud = np.array((245, 182, 92), np.float32)
        rgb = rgb * (1 - f[..., None]) + chaud * f[..., None] + chaud * (halo * m * .3)[..., None]
    return Image.frombytes("RGBa", (w, h), np.clip(np.dstack((rgb, a * 255)), 0, 255).astype(np.uint8).tobytes())


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def dome(x, y, r, n=12):
    return [(x - r + 2 * r * k / n, y - r * math.sqrt(max(0, 1 - (2 * k / n - 1) ** 2))) for k in range(n + 1)]


def collines(rng, base, ampl):
    a, b = rng.uniform(0, 6, 2)
    return [(x, base + ampl * math.sin(x / 310 + a) + .5 * ampl * math.sin(x / 130 + b)) for x in range(-MARGE, LARG + MARGE + 40, 40)] + [(LARG + MARGE, HAUT + MARGE), (-MARGE, HAUT + MARGE)]


def fenetre_arquee(x, y, w, h):
    return rect(x, y + w / 2, x + w, y + h) + dome(x + w / 2, y + w / 2, w / 2)[::-1][1:-1][::-1]
