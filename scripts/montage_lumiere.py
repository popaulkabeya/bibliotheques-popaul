"""
montage_lumiere.py — Compositeur image par image du montage --lumiere de build-une-meme-lumiere-videos.py : son pour téléphone, fond animé,
cartes (lignes en fondu, lent zoom avant), symbole qui voyage de la rangée du bas au cercle, lueur dorée à chaque raccord.
"""
import math
import re
import shutil
import subprocess
import sys
import wave

import numpy as np
from PIL import Image

W, H, FPS = 1080, 1920, 30
DEMI_PASSAGE, ZOOM, VOYAGE = 0.45, 0.03, 0.7  # s de lueur autour du raccord ; agrandissement ; s du symbole qui voyage


def ffmpeg():
    chemin = shutil.which("ffmpeg")
    if not chemin:
        try:
            import imageio_ffmpeg
            chemin = imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            sys.exit("ffmpeg introuvable : python3 -m pip install --user imageio-ffmpeg")
    return chemin


def souffles(t, instants, sr):
    """Un souffle doux à chaque raccord, le même partout : bruit filtré (1,5-6 kHz) qui enfle et s'éteint, sans note ni
    hauteur, pour ne rien hiérarchiser et ne rappeler aucun instrument de culte."""
    spectre = np.fft.rfft(np.random.default_rng(13).standard_normal((2, t.size)), axis=1)
    f = np.fft.rfftfreq(t.size, 1 / sr)
    spectre *= np.clip((f - 1000) / 500, 0, 1) * np.clip((7000 - f) / 1000, 0, 1)
    souffle = np.fft.irfft(spectre, t.size, axis=1)
    return souffle / np.abs(souffle).max() * sum(np.exp(-((t - T) / .3) ** 2) for T in instants)


def pour_telephone(chemin, sortie, sr, cible=-14.0):
    """Coupe le grave que les téléphones ne rendent pas, arrondit les crêtes, puis cale le volume sur la cible."""
    spectre = np.fft.rfft(sortie, axis=1)
    f = np.fft.rfftfreq(sortie.shape[1], 1 / sr)
    spectre *= np.clip((f - 110) / 40, 0, 1) * (1 + .45 * np.clip((f - 800) / 400, 0, 1) * np.clip((3500 - f) / 800, 0, 1))
    return caler_volume(chemin, np.tanh(np.fft.irfft(spectre, sortie.shape[1], axis=1) * 1.8) / 1.8, sr, cible)


def caler_volume(chemin, sortie, sr, cible=-14.0):
    """Mesure le volume réel et renvoie le son calé sur la cible, sans dépasser -1 dBFS. Un silence reste un silence."""
    pic = np.abs(sortie).max()
    if not pic:
        return sortie
    ecrire_wav(chemin, sortie, sr)
    mesure = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", "-i", str(chemin), "-af", "ebur128", "-f", "null", "-"],
                            capture_output=True, text=True)
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", mesure.stderr)
    if mesure.returncode or not lufs:
        sys.exit(f"Mesure du volume impossible : {chemin}")
    return sortie * min(10 ** ((cible - float(lufs[-1])) / 20), .89 / pic)


def ecrire_wav(chemin, sortie, sr):
    with wave.open(str(chemin), "wb") as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(sr)
        f.writeframes((np.clip(sortie, -1, 1).T * 32767).astype("<i2").tobytes())


def charger(png):
    """PNG transparent → (y, x, image recadrée aux couleurs prémultipliées), ou None si la couche est vide."""
    im = np.asarray(Image.open(png).convert("RGBA"), np.float32)
    ys, xs = np.nonzero(im[..., 3])
    if not ys.size:
        return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    z = im[y0:y1, x0:x1].copy()
    z[..., :3] *= z[..., 3:] / 255
    return int(y0), int(x0), z


def lueur_passage(r, th, e, p, a):
    """Lueur dorée en quart de résolution : elle monte du point où convergent les rayons et s'élargit ; ses rayons
    suivent ceux du fond (même phase a). Plafonnée : lumière douce, jamais un flash blanc."""
    rayons = (.5 + .5 * np.cos(24 * th - 2 * math.pi * a)) ** 9 * .7 + (.5 + .5 * np.cos(12 * th + 2 * math.pi * a)) ** 14 * .45
    g = e * np.exp(-(r / (.16 + .95 * p)) ** 2) * (.4 + rayons * np.exp(-r * 1.5) * np.clip(r / .1, 0, 1)
                                                   + .6 * np.exp(-(r / .09) ** 2))
    return np.clip(g, 0, .8)


def poser_symbole(image, voyage, rel, s):
    """Le symbole quitte son point de la rangée du bas, grossit en montant pour rester visible, et arrive au cercle à la
    taille et à la place exactes de la carte zoomée (s). Réduit depuis l'image du cercle, la plus nette."""
    (sy, sx, sz), (ty, tx, tz) = voyage
    p = (rel / VOYAGE) ** 2 * (3 - 2 * rel / VOYAGE)
    gonfle = 1 + .9 * math.sin(math.pi * p)
    centre = lambda y, x, z: (y + z.shape[0] / 2, x + z.shape[1] / 2)
    (ay, ax), (by, bx) = centre(sy, sx, sz), centre(ty, tx, tz)
    by, bx = H * .45 + (by - H * .45) * s, W / 2 + (bx - W / 2) * s
    h, w = (max(1, round((sz.shape[k] + (tz.shape[k] * s - sz.shape[k]) * p) * gonfle)) for k in (0, 1))
    y, x = round(ay + (by - ay) * p - h / 2), round(ax + (bx - ax) * p - w / 2)
    im = Image.frombytes("RGBa", (tz.shape[1], tz.shape[0]), np.clip(tz, 0, 255).astype(np.uint8).tobytes())
    z = np.frombuffer(im.resize((w, h), Image.BICUBIC).tobytes(), np.uint8).reshape(h, w, 4).astype(np.float32)
    a = min(1., rel / .1)
    image[y:y + h, x:x + w] = z[..., :3] * a + image[y:y + h, x:x + w] * (1 - z[..., 3:] * a / 255)


def monter_lumiere(sortie, cartes, fond_mp4, musique, voyages):
    """cartes : [(durée, couches)] bout à bout ; couche : (image, apparition, fondu). L'ouverture est lisible dès la
    première image, sur des rayons encore éclatants qui s'apaisent ; la dernière carte tient jusqu'à la fin."""
    debuts = np.cumsum([0] + [d for d, _ in cartes])
    total, raccords = float(debuts[-1]), debuts[1:-1]
    lit = subprocess.Popen([ffmpeg(), "-loglevel", "error", "-stream_loop", "-1", "-i", str(fond_mp4), "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    ecrit = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-i", str(musique), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                              "-preset", "veryfast", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac",
                              "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(sortie)], stdin=subprocess.PIPE)
    w4, h4 = W // 4, H // 4
    yy, xx = np.mgrid[0:h4, 0:w4].astype(np.float32)
    dx, dy = (xx - w4 * .5) / w4, (yy - h4 * .29) / w4
    r, th = np.hypot(dx, dy), np.arctan2(dy, dx)
    teinte = np.array((1, .8, .46), np.float32)
    lisse = lambda x: x * x * (3 - 2 * x)
    n_fond, memo = 24 * FPS, {}
    for k in range(int(total * FPS)):
        t = k / FPS
        i = min(int(np.searchsorted(debuts, t, side="right")) - 1, len(cartes) - 1)
        d, couches = cartes[i]
        rel = t - debuts[i]
        fin = 1. if i == len(cartes) - 1 else lisse(min(1., max(0., (d - .05 - rel) / .35)))
        etat = tuple((1. if i == 0 else lisse(min(1., max(0., (rel - s) / f)))) * fin for _, s, f in couches)
        montees = tuple(int(round(12 * (1 - lisse(min(1., max(0., (rel - s) / f)))))) for _, s, f in couches)
        y_min = min(c[0] for c, _, _ in couches)
        y_max = max(c[0] + c[2].shape[0] for c, _, _ in couches)
        z0, z1 = max(0, y_min - 70), min(H, y_max + 70)
        cle = (i, etat, montees)
        if memo.get("cle") != cle:
            toile = np.zeros((z1 - z0, W, 4), np.float32)
            for (c, _, _), a, m in zip(couches, etat, montees):
                if a <= 0:
                    continue
                y, x, z = c
                y = y - z0 + (m if len(couches) > 1 else 0)
                zone = toile[y:y + z.shape[0], x:x + z.shape[1]]
                zone[:] = z * a + zone * (1 - z[..., 3:] * a / 255)
            memo.update(cle=cle, image=Image.frombytes("RGBa", (W, z1 - z0), np.clip(toile, 0, 255).astype(np.uint8).tobytes()),
                        vide=not any(etat))
        image = np.frombuffer(lit.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).astype(np.float32)
        s = 1 + ZOOM * rel / d
        if not memo["vide"]:
            cx, cy = W / 2, H * .45 - z0
            carte = memo["image"].transform((W, z1 - z0), Image.AFFINE, (1 / s, 0, cx - cx / s, 0, 1 / s, cy - cy / s),
                                            Image.BICUBIC)
            pm = np.frombuffer(carte.tobytes(), np.uint8).reshape(z1 - z0, W, 4).astype(np.float32)
            image[z0:z1] = pm[..., :3] + image[z0:z1] * (1 - pm[..., 3:] / 255)
        if 1 <= i <= len(voyages) and rel < VOYAGE:
            poser_symbole(image, voyages[i - 1], rel, s)
        ecart = t - raccords
        proche = np.abs(ecart) < DEMI_PASSAGE
        if proche.any() or t < .9:
            if proche.any():
                u = float(ecart[proche][0]) / DEMI_PASSAGE
                e, p = math.cos(u * math.pi / 2) ** 2, (u + 1) / 2
            else:
                e, p = .3 * math.cos(t / .9 * math.pi / 2) ** 2, .6
            g = lueur_passage(r, th, e, p, (k % n_fond) / n_fond).astype(np.float32)
            g = np.asarray(Image.fromarray(g, "F").resize((W, H), Image.BILINEAR), np.float32)
            image = 255 - (255 - image) * (1 - g[..., None] * teinte)
        ecrit.stdin.write(np.clip(image, 0, 255).astype(np.uint8).tobytes())
    ecrit.stdin.close()
    lit.kill()
    if ecrit.wait():
        sys.exit("ffmpeg a échoué sur le montage")
    return total


def version_legere(source, cible, largeur=720):
    """Version pour WhatsApp, à petit forfait de données : petite taille, débit plafonné, son mono. Le mono est la moyenne des
    deux canaux : « -ac 1 » les additionne à 0,707 chacun et une voix au centre y prenait 3 dB de crête, jusqu'à saturer."""
    cible.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(source), "-vf", f"scale={largeur}:-2", "-c:v", "libx264",
                    "-preset", "slow", "-crf", "30", "-maxrate", "1200k", "-bufsize", "2400k", "-pix_fmt", "yuv420p",
                    "-af", "pan=mono|c0=0.5*c0+0.5*c1", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", str(cible)], check=True)
