#!/usr/bin/env python3
"""
build-une-meme-lumiere-film.py — Monte le film 3D « Une même lumière » à partir des plans Veo rangés par numéro
(docs/edition-amazon/kit-lancement/videos/dessin-anime/veo/film/1-1.mp4, …) et des quatre plans de l'essai pour la
scène 3. Chaque scène est une liste de plans coupés (début, fin) ; les plans s'enchaînent en fondu ; la citation de la
scène s'affiche en bas de l'image pendant que l'auteur la lit ; une fin floutée porte le titre. Son : la voix de l'auteur
(docs/edition-amazon/kit-lancement/film-resume-3d/narration/fr/scene-N.wav), une couleur musicale par scène (musique_film.py)
et l'ambiance propre à chaque plan, qui s'effacent sous la voix. Une scène trop courte pour sa voix est ralentie (1,4 au plus).
--lang=en : même image, voix anglaise (narration/en/), citations de *The Same Light*, couverture et carte de fin anglaises.

Usage : python3 scripts/build-une-meme-lumiere-film.py [--lang=en] [--scenes=1-5 | --scenes=1,2,3,4,5,7] [--remplacer] [--son]
        --son refait seulement la bande-son, sur l'image du film déjà monté (quelques secondes au lieu de 7 min)
"""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from montage_lumiere import caler_volume, ecrire_wav, ffmpeg, version_legere
from musique_film import musique

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("veo", ROOT / "scripts" / "build-une-meme-lumiere-veo.py")
veo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(veo)
da = veo.da
VEO = veo.DOSSIER
FILM = VEO / "film"
LARG, HAUT, FPS, FONDU, FIN = veo.LARG, veo.HAUT, veo.FPS, veo.FONDU, 8.0
LANGUE = da.kdp.LANGUE  # --lang=en, lu par le script KDP : couverture, titre et livre de l'édition anglaise
VOIX = ROOT / "docs" / "edition-amazon" / "kit-lancement" / "film-resume-3d" / "narration" / LANGUE
AVANCE, APRES, SILENCE, RALENTI_MAX = 1.0, 1.5, 1.3, 1.4  # s avant la voix, après elle, entre deux voix ; ralenti le plus fort

# Les scènes : plans (fichier, début, fin[, ralenti]) ; avance = délai avant la voix. Un plan sans ralenti prend celui de la
# scène, calculé pour que la voix tienne. Les textes à l'écran, propres à chaque langue, sont dans TEXTES.
# Les coupes écartent les défauts repérés au contrôle : flamme sous le nez (1-4), tache dans le ciel (2-1), posture de
# méditation d'une tradition particulière (5-2, écarté), fumée, mains dans la flamme (scène 3). Le 2-1 a été refait avec un ciel simple.
SCENES = {
    # la liste rapide (guerres, maladies, fumées), la salle de classe sur « aucune ne vaut une vie humaine », l'enfant sur
    # « une petite flamme », puis la lampe seule sur l'ajout de l'auteur : « une flamme pour éclairer »
    1: dict(plans=[(FILM / "1-1.mp4", .3, 3.8, 1), (FILM / "1-2.mp4", .3, 4.3, 1), (FILM / "1-3.mp4", .3, 3.8, 1), (FILM / "1-5.mp4", .3, 7.2, 1.2),
                   (FILM / "1-4.mp4", .2, 4.5, 1.4), (FILM / "5-5.mp4", .3, 5.8, 1)], avance=.8),
    2: dict(plans=[(FILM / "2-1.mp4", .2, 5.5), (FILM / "2-2.mp4", .3, 7.6), (FILM / "2-3.mp4", .3, 7.6), (FILM / "2-4.mp4", .3, 7.6)]),
    # scène 3 refaite avec les personnages de référence, pour que ce soient les mêmes voisins de la dispute à la réconciliation ;
    # la poignée de main est retournée en miroir (3-4-miroir.mp4) : Veo avait inversé leurs places
    3: dict(plans=[(FILM / "3-1.mp4", .3, 7.6), (FILM / "3-2.mp4", .2, 7.6), (FILM / "3-3.mp4", .3, 7.6), (FILM / "3-4-miroir.mp4", .3, 7.85)]),
    # le pain donné (4-4) passe avant la pièce et les sourires (4-3), pour tomber sur « donnez, à qui vous implore »
    4: dict(plans=[(FILM / "4-1.mp4", .3, 7.6), (FILM / "4-2.mp4", .3, 7.6), (FILM / "4-4.mp4", .3, 7.6), (FILM / "4-3.mp4", .3, 7.6)]),
    # elle entre, la porte close laisse passer la lumière, ses mains, la fenêtre : aucun visage sous la citation
    5: dict(plans=[(FILM / "5-1.mp4", .3, 7.85), (FILM / "5-6.mp4", .3, 7.3), (FILM / "5-3.mp4", .3, 6.3), (FILM / "5-4.mp4", .3, 5.8)]),
    # 6-5 coupé avant que l'enfant ne se retourne vers la caméra
    6: dict(plans=[(FILM / "6-1.mp4", .3, 7.6), (FILM / "6-2.mp4", .3, 7.6), (FILM / "6-3.mp4", .3, 7.6), (FILM / "6-4.mp4", .3, 7.6),
                   (FILM / "6-5.mp4", .3, 6.0)]),
    # les lampes de 7-3 sont devenues des torches de rue : plan gardé court ; la phrase du livre s'affiche quand l'auteur la dit
    7: dict(plans=[(FILM / "7-1.mp4", .3, 7.6), (FILM / "7-2.mp4", .3, 7.6), (FILM / "7-3.mp4", .3, 6.0)]),
    # « Une même lumière » tombe sur le village qui s'allume (8-3)
    8: dict(plans=[(FILM / "8-1.mp4", .3, 7.6), (FILM / "8-2.mp4", .3, 7.6), (FILM / "8-3.mp4", .3, 7.85)], avance=3.5),
}
# Par langue : la citation de chaque scène (lignes, référence, début et fin de sa lecture dans la voix de la scène, en s,
# relevés dans l'enregistrement), l'instant où l'auteur dit la phrase du livre en scène 7, la phrase, la carte de fin, le film.
TEXTES = {
    "fr": dict(
        citations={
            2: (["« Dieu est la lumière des cieux et de la terre. [&#8230;]", "C'est lumière sur lumière. [&#8230;] »"], "Coran 24, 35", 21.0, 29.75),
            3: ("Hillel", None, 21.1, 31.4),  # la citation de Hillel, déjà mise en page pour l'essai
            4: (["« Dites la vérité ; ne vous mettez point en colère ;", "donnez, à qui vous implore, du peu que vous avez.",
                 "À ces trois conditions-là, vous vous approcherez des dieux. »"], "Dhammapada 224", 9.9, 24.92),
            5: (["« [&#8230;] quand tu pries, entre dans ta chambre, ferme ta porte,", "et prie ton Père qui est là dans le lieu secret;",
                 "et ton Père, qui voit dans le secret, te le rendra. »"], "Matthieu 6, 6", 5.6, 17.95),
            6: (["« Comme l'on quitte des vêtements usés pour en prendre de nouveaux,", "ainsi l'Âme quitte les corps usés pour revêtir de nouveaux corps. »"],
                "Bhagavad-Gîtâ II, 22", 19.0, 28.85)},
        phrase=(7, 18.6), carte="E-book et broché · liens dans la description", film="une-meme-lumiere-film-fr.mp4"),
    "en": dict(
        citations={
            2: (["“God is the light of the heavens and of the earth. [&#8230;]", "It is light upon light. [&#8230;]”"], "Qur’an 24:35", None, None),
            3: (["“What is hateful to yourself,", '<span class="or">do not do</span> to your neighbor.',
                 "This is the whole law, and the rest is its commentary” [&#8230;]"], "Babylonian Talmud, Shabbat 31a (Hillel)", None, None),
            4: (["“Speak the truth; do not give way to anger;", "give, to whoever implores you, from the little you have.",
                 "On these three conditions, you will draw near to the gods.”"], "Dhammapada 224", None, None),
            5: (["“[&#8230;] when you pray, go into your room, shut your door,", "and pray to your Father who is there in the secret place;",
                 "and your Father, who sees in secret, will repay you.”"], "Matthew 6:6", None, None),
            6: (["“As one casts off worn-out garments to take new ones,", "so the Soul casts off worn-out bodies to put on new bodies.”"],
                "Bhagavad-Gita II, 22", None, None)},
        phrase=(7, None), carte="E-book and paperback · links in the description", film="the-same-light-film-en.mp4"),
}[LANGUE]
PHRASE = {"fr": "Rapprocher n&#39;est pas confondre.", "en": "To bring together is not to confuse."}[LANGUE]
LIVRE = (ROOT / da.kdp.E["source"]).read_text(encoding="utf-8")


def couches_citation(lignes, reference):
    """Une couche par ligne puis la référence, vérifiées mot pour mot contre le livre (le texte sans « […] », guillemets ni balises)."""
    livre = " ".join(re.sub(r"<[^>]+>", "", LIVRE).split())
    for morceau in re.split(r"\[&#8230;\]", re.sub(r"[«»“”]|<[^>]+>", "", " ".join(lignes))):
        morceau = " ".join(morceau.split())
        if morceau and morceau.lower() not in livre.lower():
            sys.exit(f"Citation infidèle au livre : {morceau}")
    en = da.vid.v.en_html
    html = [f'<div class="l" style="top:{56 + 84 * k}px">{en(ligne).replace("[&#8230;]", "<span class=cr>[&#8230;]</span>")}</div>'
            for k, ligne in enumerate(lignes)]
    if reference:
        html.append(f'<div class="l src" style="top:{56 + 84 * len(lignes) + 14}px">{reference}</div>')
    return [da.texte(h) for h in html]


def carte_fin():
    """La couverture, le titre, l'auteur, et où trouver le livre."""
    k = da.kdp
    return da.texte(
        f'<div style="position:absolute;left:0;right:0;top:100px;text-align:center">'
        f'<img src="{k.COVER_JPG.as_uri()}" style="height:560px;border-radius:6px;box-shadow:0 30px 80px rgba(0,0,0,.6)">'
        f'<div style="margin-top:38px;font-family:\'Cormorant Garamond\',serif;font-weight:600;font-size:72px;letter-spacing:.08em;'
        f'text-transform:uppercase;color:#f8efd8">{k.TITRE}</div>'
        f'<div style="margin-top:8px;font-family:\'EB Garamond\',serif;font-size:32px;letter-spacing:.3em;text-transform:uppercase;'
        f'color:#e9d8ad">{k.AUTEUR}</div>'
        f'<div style="margin-top:26px;font-family:\'EB Garamond\',serif;font-size:38px;color:#f1d58e">{TEXTES["carte"]}</div>'
        f'</div>')


def charger_wav(chemin):
    """(canaux × échantillons entre -1 et 1, fréquence) d'un WAV 16 bits, mono ou stéréo."""
    with wave.open(str(chemin)) as f:
        return np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, f.getnchannels()).T / 32767, f.getframerate()


def sous_la_voix(parole, sr):
    """Courbe de 0 à 1 qui monte quand l'auteur parle : les pauses de moins de 1,2 s restent couvertes pour que la musique ne
    pompe pas entre deux phrases ; elle descend en .3 s, un quart de seconde avant la voix, et remonte en .9 s."""
    pas = int(.05 * sr)
    n = parole.shape[1] // pas
    actif = np.sqrt((parole[0, :n * pas].reshape(n, pas) ** 2).mean(1)) > 10 ** (-45 / 20)
    noyau = np.ones(round(1.2 / .05))
    actif = np.convolve(actif.astype(float), noyau, "same") > 0
    actif = ~(np.convolve((~actif).astype(float), noyau, "same") > 0)  # fermeture : seules les pauses courtes sont bouchées
    courbe, e = np.zeros(n), 0.
    for i, a in enumerate(actif):
        e += (a - e) * (.05 / .3 if a > e else .05 / .9)
        courbe[i] = e
    return np.interp(np.arange(parole.shape[1]) + .25 * sr, np.arange(n) * pas + pas / 2, courbe)


def normaliser(entree, sortie, cible=-16.0, crete=-2.0):
    """Volume à -16 LUFS (niveau d'usage pour une narration) par un simple gain, arrêté avant que les crêtes vraies passent
    -2 dBTP. Pas de loudnorm : faute de pouvoir rester linéaire, il passait en mode dynamique, remontait les passages calmes,
    et l'AAC débordait ensuite de 5 dB."""
    mesure = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", "-i", str(entree), "-af", "ebur128=peak=true", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
    resume = mesure[mesure.rfind("Summary"):]
    i, tp = re.search(r"I:\s+(-?[\d.]+) LUFS", resume), re.search(r"Peak:\s+(-?[\d.]+) dBFS", resume)
    if "Summary" not in mesure or not i or not tp:
        sys.exit("Mesure du volume impossible")
    gain = min(cible - float(i.group(1)), crete - float(tp.group(1)))
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(entree), "-af", f"volume={gain:.2f}dB", str(sortie)], check=True)
    return sortie


def fabriquer_son(plans, bornes, voix, total, tmp):
    """La bande-son dans tmp : ambiance de chaque plan enchaînée comme l'image, musique par scène, voix de l'auteur posée à
    ses instants (début, échantillons) ; la musique et les lieux s'effacent sous la voix. Renvoie le WAV final."""
    ambiance = tmp / "ambiance.wav"
    entrees, filtres, prec = [], [], None
    for i, (chemin, d, f, r) in enumerate(plans):
        entrees += ["-i", str(chemin)]
        etire = f"atempo={1 / r:.4f}," if r != 1 else ""  # l'ambiance s'étire avec le plan ralenti
        filtres.append(f"[{i}:a]atrim={d}:{f},asetpts=PTS-STARTPTS,{etire}loudnorm=I=-24:TP=-4:LRA=7,aresample=48000,"  # chaque lieu à son niveau
                       f"aformat=channel_layouts=stereo[a{i}]")
        if prec is None:
            prec = f"a{i}"
        else:
            filtres.append(f"[{prec}][a{i}]acrossfade=d={FONDU}[x{i}]")
            prec = f"x{i}"
    filtres.append(f"[{prec}]apad=whole_dur={total}[sortie]")
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", *entrees, "-filter_complex", ";".join(filtres), "-map", "[sortie]",
                    "-t", str(total), str(ambiance)], check=True)
    amb, sr = charger_wav(ambiance)
    parole = np.zeros((2, amb.shape[1]))
    for v0, p in voix:
        i = int(v0 * sr)
        p = p[:, :parole.shape[1] - i]
        parole[:, i:i + p.shape[1]] += p
    jusqua_la_fin = bornes[:-1] + [(*bornes[-1][:1], total, bornes[-1][2])]  # la musique de la dernière scène tient sous la carte de fin
    mus = caler_volume(tmp / "mus.wav", musique(jusqua_la_fin, total, sr), sr, -20.0)
    amb = caler_volume(tmp / "amb.wav", amb, sr, -22.0)  # l'ambiance des lieux devant, la musique dessous
    parole = caler_volume(tmp / "voix.wav", parole, sr, -15.0)
    n = min(mus.shape[1], amb.shape[1], parole.shape[1])
    e = sous_la_voix(parole[:, :n], sr)
    fond = (mus[:, :n] * (1 - .7 * e) + amb[:, :n] * (1 - .6 * e))  # la musique et les lieux s'effacent quand l'auteur parle
    melange = np.tanh(fond / .3) * .3 + parole[:, :n]  # arrondit les bruits secs des ambiances, pas la voix
    son, limite = tmp / "son.wav", tmp / "son-limite.wav"
    ecrire_wav(son, caler_volume(son, melange, sr, -18.0), sr)
    # +2,5 dB, crêtes tenues sous -4,4 dBFS : la voix, très présente au micro, perd 3 à 5 dB sur ses crêtes, rien ailleurs
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(son), "-af", "alimiter=level_in=1.334:limit=0.6:attack=5:release=60:level=0",
                    str(limite)], check=True)
    son = normaliser(limite, tmp / "son-final.wav")
    return son


def main():
    m = re.search(r"--scenes=([\d,-]+)", " ".join(sys.argv[1:]))
    if m and "-" in m.group(1):
        a, b = m.group(1).split("-")
        numeros = list(range(int(a), int(b) + 1))
    else:
        numeros = [int(x) for x in m.group(1).split(",")] if m else sorted(SCENES)
    plans, citations, symboles, bornes, voix, t, fin_voix = [], [], [], [], [], 0., -99.
    minutage = json.loads((VOIX / "minutage.json").read_text()) if (VOIX / "minutage.json").exists() else {}
    tx, fin = da.textes(), carte_fin()
    phrase = da.texte(f'<div class="l reponses" style="top:250px">{PHRASE}</div>')  # même mise en page que l'essai
    for n in numeros:
        sc = SCENES[n]
        for chemin, *_ in sc["plans"]:
            if not chemin.exists():
                sys.exit(f"Plan manquant : {chemin.name}")
        parole, sr_voix = charger_wav(VOIX / f"scene-{n}.wav")
        if sr_voix != 48000:
            sys.exit(f"scene-{n}.wav doit être à 48 kHz")
        # l'image est coupée sur la voix française : les autres langues gardent le même montage, sauf qu'une voix plus longue
        # allonge sa scène (un peu plus de ralenti), pour finir avant la coupe avec sa citation encore à l'écran
        with wave.open(str(VOIX.parent / "fr" / f"scene-{n}.wav")) as f:
            duree_voix = max(f.getnframes() / f.getframerate(), parole.shape[1] / sr_voix)
        avance = max(sc.get("avance", AVANCE), fin_voix + SILENCE - t)  # la voix d'avant a pu déborder sur cette scène
        # ralenti de la scène : juste assez pour que la voix tienne, avec un temps de silence après elle
        fixes = sum((f - d) * r[0] - FONDU for _, d, f, *r in sc["plans"] if r)
        libres = [f - d for _, d, f, *r in sc["plans"] if not r]
        ralenti = 1.
        if libres:
            ralenti = (avance + duree_voix + APRES - fixes + FONDU * len(libres)) / sum(libres)
            ralenti = 1. if ralenti < 1.03 else round(min(ralenti, RALENTI_MAX), 2)
        debut_scene = t
        for chemin, d, f, *r in sc["plans"]:
            r = r[0] if r else ralenti
            plans.append((chemin, d, f, r))
            t += (f - d) * r - FONDU
        v0 = debut_scene + avance
        voix.append((v0, parole))
        fin_voix = v0 + duree_voix
        bornes.append((debut_scene, t, n))
        print(f"Scène {n} : {debut_scene:.1f}-{t:.1f} s, ralenti {ralenti}, voix {v0:.1f}-{fin_voix:.1f} s")
        reperes = minutage.get(str(n), {})
        if n in TEXTES["citations"]:  # affichée pendant que l'auteur la lit
            lignes, ref, c0, c1 = TEXTES["citations"][n]
            if c0 is None and "citation" in reperes:  # voix anglaise : instants notés à sa fabrication
                c0, c1 = reperes["citation"]
            if c0 is None:
                sys.exit(f"Scène {n} : relever dans scene-{n}.wav le début et la fin de la lecture de la citation")
            couches = tx["citation"] if lignes == "Hillel" else couches_citation(lignes, ref)
            citations.append((couches, v0 + c0 - .3, min(v0 + c1 + APRES, t + FONDU - .3), len(couches)))
        if n == TEXTES["phrase"][0]:  # les cinq symboles un à un, puis la phrase du livre au moment où l'auteur la dit
            instant = TEXTES["phrase"][1] if TEXTES["phrase"][1] is not None else reperes.get("phrase")
            if instant is None:
                sys.exit(f"Scène {n} : relever dans scene-{n}.wav l'instant de la phrase du livre")
            s0 = v0 + instant - 2.2
            symboles.append((s0, max(s0 + 6.5, t + FONDU - .2)))
    duree_plans = t + FONDU
    total = duree_plans + FIN
    contigus = numeros == list(range(numeros[0], numeros[-1] + 1))
    suffixe = "" if LANGUE == "fr" else f"-{LANGUE}"
    film = FILM / (TEXTES["film"] if numeros == sorted(SCENES) else f"apercu-scenes-{numeros[0]}-a-{numeros[-1]}{suffixe}.mp4" if contigus
                   else f"apercu-scenes-{'-'.join(map(str, numeros))}{suffixe}.mp4")
    if film.exists() and "--remplacer" not in sys.argv and "--son" not in sys.argv:
        sys.exit(f"{film} existe déjà : ajoutez --remplacer")
    y = np.arange(HAUT, dtype=np.float32)[:, None, None]
    bas = 1 - .62 * np.clip((y - 560) / 400, 0, 1) ** 1.4
    lisse = da.lisse

    def habiller(image, t):
        image = image.copy()  # les textes ne doivent pas marquer l'image d'origine, floutée ensuite pour la fin
        for couches, q0, q1, n in citations:
            v = lisse((t - q0 + .6) / .6) * (1 - lisse((t - q1) / .4))
            if v <= 0:
                continue
            image = image * (1 - (1 - bas) * v)
            for k, couche in enumerate(couches):
                dt = 1.3 * k if k < n - 1 else 1.3 * (n - 2) + 1.6
                a = lisse((t - q0 - dt) / .55) * (1 - lisse((t - q1) / .4))
                da.poser(image, couche, a, 660 + int(10 * (1 - lisse((t - q0 - dt) / .55))))
        for s0, s1 in symboles:  # les cinq symboles un à un, dans l'ordre d'apparition des traditions, puis la phrase du livre
            fin_s = 1 - lisse((t - s1) / .4)
            for k, couche in enumerate(tx["symboles"]):
                da.poser(image, couche, lisse((t - s0 - .35 * k) / .4) * fin_s)
            da.poser(image, phrase, lisse((t - s0 - 2.2) / .5) * fin_s)
        return image

    def filmer(muet):
        ecrit = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LARG}x{HAUT}", "-r", str(FPS),
                                  "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(muet)], stdin=subprocess.PIPE)
        k, derniere = 0, None
        for im in veo.enchainer(plans):
            derniere = im
            ecrit.stdin.write(np.clip(habiller(im, k / FPS), 0, 255).astype(np.uint8).tobytes())
            k += 1
        flou = np.asarray(Image.fromarray(derniere.astype(np.uint8)).filter(ImageFilter.GaussianBlur(22)), np.float32) * .3
        for j in range(round(FIN * FPS)):
            e = j / FPS
            image = derniere * (1 - lisse(e / .9)) + flou * lisse(e / .9)
            image = habiller(image, duree_plans + e)
            a = lisse((e - max([1.2] + [s1 - duree_plans + .4 for _, s1 in symboles])) / .8)
            da.poser(image, fin, a, int(10 * (1 - a)))
            image = image * (1 - lisse((e - FIN + .9) / .9))
            ecrit.stdin.write(np.clip(image, 0, 255).astype(np.uint8).tobytes())
        ecrit.stdin.close()
        if ecrit.wait():
            sys.exit("ffmpeg a échoué sur l'image")

    with tempfile.TemporaryDirectory(prefix="uml-film-") as tmp:
        tmp = Path(tmp)
        if "--son" in sys.argv:  # seulement le son, posé sur l'image du film déjà monté
            if not film.exists():
                sys.exit(f"{film.name} n'existe pas encore : montez d'abord le film entier")
            muet = film
        else:
            muet = tmp / "image.mp4"
            filmer(muet)
        son = fabriquer_son(plans, bornes, voix, total, tmp)
        sortie = tmp / film.name
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(muet), "-i", str(son), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(sortie)], check=True)
        shutil.move(sortie, film)
    version_legere(film, FILM / "whatsapp" / film.name, largeur=1280)
    print(film, f"— {total:.1f} s")


if __name__ == "__main__":
    main()
