#!/usr/bin/env python3
"""
build-une-meme-lumiere-voix-en.py — Narration anglaise du film « The Same Light » avec le timbre de l'auteur, à sa demande :
le modèle libre Chatterbox (Resemble AI, licence MIT) reproduit sa voix à partir d'un extrait de sa narration française
(narration/en/reference-voix-fr.wav, 12,6 s du texte 6). Chaque phrase est générée à part (gardée dans narration/en/phrases/
pour ne pas la refaire) puis posée : les phrases repères (début de citation, « Sometimes… ») démarrent au même instant que
dans la voix française, pour tomber sur les mêmes images, et les pauses d'avant s'allongent d'autant. On sait donc à quel
instant chaque citation commence et finit : build-une-meme-lumiere-film.py --lang=en le lit dans narration/en/minutage.json. Voix synthétique : à déclarer par écrit (description, générique). Chatterbox marque ses sons d'un
filigrane inaudible (Perth), mais il ne survit pas au mélange avec la musique du film : il ne prouve rien sur le film fini.

Usage (environnement à part, Chatterbox demande torch 2.6) :
  ~/.venvs/chatterbox/bin/python scripts/build-une-meme-lumiere-voix-en.py [--scenes=1,3] [--graine=7] [--refaire]
  --refaire : régénère les phrases au lieu de reprendre celles déjà gardées
"""
import hashlib
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent.parent
VOIX = ROOT / "docs" / "edition-amazon" / "kit-lancement" / "film-resume-3d" / "narration" / "en"
REFERENCE = VOIX / "reference-voix-fr.wav"
FFMPEG = Path.home() / ".local" / "bin" / "ffmpeg"

# Le texte de Narration-EN.md, phrase par phrase : (texte, pause après en s, rôle[, début visé]). Rôle « citation » : affichée
# à l'écran pendant sa lecture ; « phrase » : la phrase du livre sous les cinq symboles (scène 7). Début visé : l'instant où la
# même phrase commence dans la voix française (scene-N.wav), relevé à la transcription. Citations mot pour mot du livre.
TEXTE = {
    1: [("The world as it is: wars, diseases, smoke.", 1.2, None),
        ("Wars never lack reasons; none of them is worth a human life, and there is always a way to peace.", 1.2, None),
        ("Sometimes, everything begins with a small flame.", 1.4, None, 16.46),
        ("No, not a flame to burn, but rather a flame to give light.", 0, None)],
    2: [("For three thousand years, five great families of texts have spoken of this light: "
         "Hinduism, Judaism, Buddhism, Christianity and Islam.", .8, None),
        ("I wanted to listen to them side by side.", 1.2, None),
        ("The Qur'an says:", .7, None),
        ("God is the light of the heavens and of the earth.", 1.2, "citation", 21.0),
        ("It is light upon light.", 0, "citation")],
    3: [("With others, the first rule is almost everywhere the same: all five traditions know the Golden Rule.", .8, None),
        ("In the first century before the Common Era, the sage Hillel made it the summary of the whole Law:", .9, None),
        ("What is hateful to yourself, do not do to your neighbor.", .5, "citation", 21.1),
        ("This is the whole law, and the rest is its commentary.", 0, "citation")],
    4: [("Then comes conduct: the true word, the fair scale, the gift.", .8, None),
        ("The Buddha brings it down to three simple things:", .8, None),
        ("Speak the truth; do not give way to anger; give, to whoever implores you, from the little you have.", .6, "citation", 9.9),
        ("On these three conditions, you will draw near to the gods.", 0, "citation")],
    5: [("Then the inner life, far from other eyes.", .7, None),
        ("Jesus teaches:", .7, None),
        ("When you pray, go into your room, shut your door, and pray to your Father who is there in the secret place;", .5, "citation", 5.6),
        ("and your Father, who sees in secret, will repay you.", 0, "citation")],
    6: [("No tradition looks away from death.", .6, None),
        ("All of them ask us to prepare for it, and all affirm that death does not have the last word.", .9, None),
        ("Krishna consoles Arjuna:", 1.2, None, 13.07),
        ("As one casts off worn-out garments to take new ones, so the Soul casts off worn-out bodies to put on new bodies.", 0, "citation", 19.0)],
    7: [("These five voices answer one another.", .6, None),
        ("Yet they do not say the same thing: one God, several faces, or no God; revelation or awakening; one life or several.", 2.0, None),
        ("To bring together is not to confuse.", 0, "phrase", 18.65)],
    8: [("The light we receive does not diminish when we share it.", 4.5, None),
        ("The Same Light.", 0, None, 9.58)],
}
SR = 48000
PHRASES = VOIX / "phrases"
# Phrases reprises avec une autre graine, (scène, phrase) → graine : la prise par défaut prononçait mal un mot que la
# transcription relevait à chaque écoute. Choisies parmi plusieurs prises, celle où le mot est bien entendu.
# Revue Fable et Codex : six autres phrases reprises (affirm, who is there, who sees in secret, consoles, casts off, fair scale),
# et la fin de Hillel sans la pause après « and » ; choisies par score forcé Whisper base et small.en contre les mauvaises écoutes.
GRAINES = {(3, 2): 51, (3, 4): 23, (4, 1): 61, (5, 3): 51, (5, 4): 23, (6, 2): 51, (6, 3): 11, (6, 4): 51, (7, 2): 37, (8, 1): 37}
# Le modèle parle à 162 mots/min, trop vite au goût de l'auteur : chaque phrase est ralentie de 20 % (atempo garde la hauteur
# de la voix), vers 130 mots/min. Ralentir le modèle lui-même (cfg_weight bas) brouillait la prononciation.
TEMPO = .8


def rogner(son, sr, seuil_db=-45):
    """Retire le silence au début et à la fin d'une phrase générée : est silence ce qui reste à plus de 25 dB sous la partie la
    plus forte (seuil_db + 20) ; on garde 40 ms d'air de chaque côté."""
    pas = int(.01 * sr)
    n = len(son) // pas
    niveaux = 20 * np.log10(np.sqrt((son[:n * pas].reshape(n, pas) ** 2).mean(1)) + 1e-9)
    actifs = np.nonzero(niveaux > niveaux.max() + seuil_db + 20)[0]
    if not actifs.size:
        return son
    a, b = max(0, actifs[0] * pas - 4 * pas), min(len(son), (actifs[-1] + 1) * pas + 4 * pas)
    son = son[a:b].copy()
    f = int(.015 * sr)
    son[:f] *= np.linspace(0, 1, f)
    son[-f:] *= np.linspace(1, 0, f)
    return son


def ralentir(son, tempo):
    """La phrase jouée plus lentement, à hauteur de voix égale."""
    if tempo == 1:
        return son
    sortie = subprocess.run([str(FFMPEG), "-loglevel", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-",
                             "-af", f"atempo={tempo}", "-f", "f64le", "-"], input=son.astype("<f8").tobytes(), capture_output=True, check=True)
    return np.frombuffer(sortie.stdout, "<f8").copy()


PAUSE_MAX = 3.5  # s : au-delà, un silence s'entend comme un trou ; la phrase repère arrive alors un peu plus tôt


def poser(durees, pauses, vises):
    """Débuts des phrases : chacune suit la précédente après sa pause. Pour qu'une phrase repère démarre à son début visé,
    les pauses qui y mènent (depuis le repère précédent) s'allongent au prorata, sans dépasser PAUSE_MAX ni raccourcir
    une pause prévue."""
    debuts, precedent, premier, t_fin = [0.] * len(durees), None, 0, 0.
    for j in [k for k, v in enumerate(vises) if v is not None] + [len(durees)]:
        libres = range(premier, j)  # phrases posées librement avant le repère j
        menant = ([precedent] if precedent is not None else []) + list(libres)  # pauses qui mènent au repère
        etire = 1.
        if j < len(durees) and sum(pauses[k] for k in menant):
            etire = max(1., (vises[j] - t_fin - sum(durees[k] for k in libres)) / sum(pauses[k] for k in menant))

        def pause(k):
            return min(pauses[k] * etire, max(pauses[k], PAUSE_MAX))
        t = t_fin + (pause(precedent) if precedent is not None else 0)
        for k in libres:
            debuts[k] = t
            t += durees[k] + pause(k)
        if j < len(durees):
            debuts[j], t_fin = t, t + durees[j]
            precedent, premier = j, j + 1
    return debuts


def main():
    m = re.search(r"--scenes=([\d,]+)", " ".join(sys.argv[1:]))
    numeros = [int(x) for x in m.group(1).split(",")] if m else sorted(TEXTE)
    m = re.search(r"--graine=(\d+)", " ".join(sys.argv[1:]))
    graine = int(m.group(1)) if m else 7
    modele = None
    PHRASES.mkdir(exist_ok=True)
    chemin_minutage = VOIX / "minutage.json"
    minutage = json.loads(chemin_minutage.read_text()) if chemin_minutage.exists() else {}
    for n in numeros:
        sons = []
        for k, (texte, pause, role, *vise) in enumerate(TEXTE[n]):
            # une phrase gardée se reprend telle quelle : même texte, même graine, même référence
            g = GRAINES.get((n, k + 1), graine + 100 * n + k)
            cle = hashlib.sha1(f"{texte}|{g}|{REFERENCE.stat().st_size}".encode()).hexdigest()[:10]
            garde = PHRASES / f"scene-{n}-{k + 1}-{cle}.npy"
            if garde.exists() and "--refaire" not in sys.argv:
                son = np.load(garde)
            else:
                if modele is None:
                    from chatterbox.tts import ChatterboxTTS
                    modele = ChatterboxTTS.from_pretrained(device="mps" if torch.backends.mps.is_available() else "cpu")
                torch.manual_seed(g)
                son = modele.generate(texte, audio_prompt_path=str(REFERENCE), exaggeration=.5, cfg_weight=.5)
                son = son.squeeze(0).cpu().numpy().astype(np.float64)
                son = np.interp(np.arange(int(len(son) * SR / modele.sr)) * modele.sr / SR, np.arange(len(son)), son)  # 24 → 48 kHz
                son = rogner(son, SR)
                np.save(garde, son)
            sons.append(ralentir(son, TEMPO))
            print(f"  scène {n}, phrase {k + 1} : {len(sons[-1]) / SR:.1f} s — {texte[:60]}", flush=True)
        durees = [len(x) / SR for x in sons]
        debuts = poser(durees, [e[1] for e in TEXTE[n]], [e[3] if len(e) > 3 else None for e in TEXTE[n]])
        piste, reperes = np.zeros(int((debuts[-1] + durees[-1]) * SR) + 1), {}
        for (texte, pause, role, *_), son, t in zip(TEXTE[n], sons, debuts):
            i = int(t * SR)
            piste[i:i + len(son)] += son
            if role == "citation":
                reperes.setdefault("citation", [round(t, 2), None])[1] = round(t + len(son) / SR, 2)
            elif role == "phrase":
                reperes["phrase"] = round(t, 2)
        brut = VOIX / f"scene-{n}-brut.wav"
        with wave.open(str(brut), "wb") as f:
            f.setnchannels(1), f.setsampwidth(2), f.setframerate(SR)
            f.writeframes((np.clip(piste, -1, 1) * 32767).astype("<i2").tobytes())
        # même finition que la voix française : coupe des graves, niveau -16 LUFS, crêtes sous -2 dBTP
        subprocess.run([str(FFMPEG), "-y", "-loglevel", "error", "-i", str(brut), "-af",
                        "highpass=f=80,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000", "-ac", "1", "-c:a", "pcm_s16le",
                        str(VOIX / f"scene-{n}.wav")], check=True)
        brut.unlink()
        minutage[str(n)] = reperes
        print(f"Scène {n} : {len(piste) / SR:.1f} s, débuts {[round(x, 1) for x in debuts]}", reperes, flush=True)
    chemin_minutage.write_text(json.dumps(minutage, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
