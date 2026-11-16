#!/usr/bin/env python3
"""
build-une-meme-lumiere-veo.py — Monte l'essai 3D de la Règle d'or à partir des plans générés par l'auteur dans Flow (Veo) :
plans enchaînés en fondu, citation de Hillel en bas de l'image pendant que la lampe apaise les voisins, puis un épilogue
sur la dernière image floutée (les cinq symboles, « Rapprocher n'est pas confondre. », le titre). Son : la nappe des
capsules, avec l'ambiance des plans en dessous. Les couches de texte sont celles de l'essai en papier découpé.

Usage : python3 scripts/build-une-meme-lumiere-veo.py [--remplacer]
        plans attendus dans docs/edition-amazon/kit-lancement/videos/dessin-anime/veo/ (un plan absent est sauté)
"""
import collections
import importlib.util
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from montage_lumiere import caler_volume, ecrire_wav, ffmpeg, version_legere

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("dessin", ROOT / "scripts" / "build-une-meme-lumiere-dessin-anime.py")
da = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(da)
DOSSIER = ROOT / "docs" / "edition-amazon" / "kit-lancement" / "videos" / "dessin-anime" / "veo"
LARG, HAUT, FPS = 1920, 1080, 30
FONDU, EPILOGUE = .5, 7.5  # s
# (fichier, début, fin) : on coupe les défauts repérés (voisins qui s'en vont à la fin du 1, fumée à la fin du 3b, mains dans la flamme au début du 4)
PLANS = [("plan-1.mp4", .3, 5.9), ("plan-3a.mp4", .2, 7.6), ("plan-3b.mp4", .2, 5.6), ("plan-4.mp4", 3.6, 7.85)]


def lire(chemin, debut, fin, ralenti=1.0):
    """Les images d'un plan, coupé et mis au format du film. Ralenti > 1 étire le plan en calculant les images intermédiaires.
    Le compte d'images est toujours exact (la dernière est répétée s'il en manque) pour que le son reste calé sur l'image."""
    n = round((fin - debut) * ralenti * FPS)
    filtre = (f"scale={LARG}:{HAUT},fps={FPS}" if ralenti == 1 else
              f"setpts={ralenti}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale={LARG}:{HAUT}")
    p = subprocess.Popen([ffmpeg(), "-loglevel", "error", "-ss", str(debut), "-i", str(chemin), "-t", str(fin - debut),
                          "-vf", filtre, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    image = None
    for _ in range(n):
        octets = p.stdout.read(LARG * HAUT * 3)
        if len(octets) == LARG * HAUT * 3:
            image = np.frombuffer(octets, np.uint8).reshape(HAUT, LARG, 3).astype(np.float32)
        elif image is None:
            break
        yield image
    p.kill()


def enchainer(plans):
    """Les plans (fichier, début, fin[, ralenti]) bout à bout, chacun entrant en fondu sur la fin du précédent."""
    n_fondu, file = round(FONDU * FPS), collections.deque()
    for chemin, debut, fin, *ralenti in plans:
        images = lire(chemin, debut, fin, *ralenti)
        for k, a in enumerate(list(file)):
            b = next(images)
            s = (k + 1) / (len(file) + 1)
            yield a * (1 - s) + b * s
        file.clear()
        for im in images:
            file.append(im)
            if len(file) > n_fondu:
                yield file.popleft()
    yield from file


def main():
    plans = [(DOSSIER / f, d, fin) for f, d, fin in PLANS if (DOSSIER / f).exists()]
    absents = [f for f, _, _ in PLANS if not (DOSSIER / f).exists()]
    if absents:
        print("Plans absents, sautés :", ", ".join(absents))
    noms = [p.name for p, _, _ in plans]
    if "plan-3a.mp4" not in noms or "plan-4.mp4" not in noms:
        sys.exit("Il faut au moins plan-3a.mp4 et plan-4.mp4")
    film = DOSSIER / ("essai-veo-regle-d-or.mp4" if not absents else "essai-veo-regle-d-or-incomplet.mp4")
    if film.exists() and "--remplacer" not in sys.argv:
        sys.exit(f"{film} existe déjà : ajoutez --remplacer")
    debuts, t = {}, 0.
    for chemin, d, fin in plans:
        debuts[chemin.name] = t
        t += fin - d - FONDU
    duree_plans = t + FONDU
    total = duree_plans + EPILOGUE
    tx = da.textes()
    q0, q1 = debuts["plan-3a.mp4"] + 4.4, debuts["plan-4.mp4"] + .3  # la citation, du geste de l'enfant à la poignée de main
    y = np.arange(HAUT, dtype=np.float32)[:, None, None]
    bas = 1 - .62 * np.clip((y - 560) / 400, 0, 1) ** 1.4  # assombrit le bas de l'image sous la citation
    lisse = da.lisse

    def habiller(image, t):
        v = lisse((t - q0 + .6) / .6) * (1 - lisse((t - q1) / .4))
        if v > 0:
            image = image * (1 - (1 - bas) * v)
            for couche, dt in zip(tx["citation"], (0, 1.3, 2.7, 4.3)):
                a = lisse((t - q0 - dt) / .55) * (1 - lisse((t - q1) / .4))
                da.poser(image, couche, a, 660 + int(10 * (1 - lisse((t - q0 - dt) / .55))))
        return image

    with tempfile.TemporaryDirectory(prefix="uml-veo-") as tmp:
        tmp = Path(tmp)
        muet = tmp / "image.mp4"
        ecrit = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LARG}x{HAUT}", "-r", str(FPS),
                                  "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(muet)], stdin=subprocess.PIPE)
        k, derniere = 0, None
        for im in enchainer(plans):
            derniere = im
            ecrit.stdin.write(np.clip(habiller(im, k / FPS), 0, 255).astype(np.uint8).tobytes())
            k += 1
        # épilogue : la dernière image s'estompe dans le flou, les cinq symboles arrivent un à un, puis le titre
        flou = np.asarray(Image.fromarray(derniere.astype(np.uint8)).filter(ImageFilter.GaussianBlur(22)), np.float32) * .32
        for j in range(round(EPILOGUE * FPS)):
            e = j / FPS
            s = lisse(e / .9)
            image = derniere * (1 - s) + flou * s
            z = 1 + .03 * e / EPILOGUE
            image = np.asarray(Image.fromarray(np.clip(image, 0, 255).astype(np.uint8)).transform(
                (LARG, HAUT), Image.AFFINE, (1 / z, 0, 960 - 960 / z, 0, 1 / z, 540 - 540 / z), Image.BILINEAR), np.float32)
            fin_s = 1 - lisse((e - 3.3) / .5)
            for n, couche in enumerate(tx["symboles"]):
                a = lisse((e - .9 - .35 * n) / .4)
                da.poser(image, couche, a * fin_s, 330 + int(12 * (1 - a)))
            da.poser(image, tx["reponses"], lisse((e - 2.6) / .5) * fin_s, 330)
            a = lisse((e - 3.9) / .7)
            da.poser(image, tx["titre"], a, 360 + int(10 * (1 - a)))
            image = image * (1 - lisse((e - EPILOGUE + .8) / .8))
            ecrit.stdin.write(np.clip(image, 0, 255).astype(np.uint8).tobytes())
        ecrit.stdin.close()
        if ecrit.wait():
            sys.exit("ffmpeg a échoué sur l'image")

        # le son : l'ambiance des plans, enchaînée comme les images, sous la nappe des capsules
        ambiance = tmp / "ambiance.wav"
        entrees, filtres, prec = [], [], None
        for i, (chemin, d, fin) in enumerate(plans):
            entrees += ["-i", str(chemin)]
            filtres.append(f"[{i}:a]atrim={d}:{fin},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[a{i}]")
            if prec is None:
                prec = f"a{i}"
            else:
                filtres.append(f"[{prec}][a{i}]acrossfade=d={FONDU}[x{i}]")
                prec = f"x{i}"
        filtres.append(f"[{prec}]apad=whole_dur={total}[sortie]")
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", *entrees, "-filter_complex", ";".join(filtres), "-map", "[sortie]",
                        "-t", str(total), str(ambiance)], check=True)
        nappe = tmp / "nappe.wav"
        da.vid.nappe(nappe, total, instants=(q0, duree_plans))

        def charger_wav(chemin):
            with wave.open(str(chemin)) as f:
                return np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2).T / 32767, f.getframerate()
        musique, sr = charger_wav(nappe)
        amb, _ = charger_wav(ambiance)
        amb = caler_volume(tmp / "amb-cale.wav", amb, sr, -27.0)
        n = min(musique.shape[1], amb.shape[1])
        son = tmp / "son.wav"
        ecrire_wav(son, caler_volume(son, musique[:, :n] * .9 + amb[:, :n], sr), sr)
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(muet), "-i", str(son), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(film)], check=True)
    version_legere(film, DOSSIER / "whatsapp" / film.name, largeur=1280)
    print(film, f"— {total:.1f} s")


if __name__ == "__main__":
    main()
