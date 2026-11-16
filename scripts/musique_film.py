"""
musique_film.py — Musique du film « Une même lumière » : une couleur par scène au lieu d'une seule nappe. Chaque scène a
ses accords, son niveau et sa clarté ; elles se fondent l'une dans l'autre en 1,5 s, avec un souffle doux à chaque
changement. Aucun instrument de culte : sons purs synthétisés, réverbération par convolution.
"""
import math

import numpy as np

from montage_lumiere import souffles

# n° de scène → (accords successifs en Hz, niveau, clarté des harmoniques, scintillement aigu)
PALETTES = {
    1: ([(73.42, 110.0, 174.61)], .55, 0., 0.),  # le monde tel qu'il va : ré mineur grave, nu
    2: ([(146.83, 220.0, 293.66), (196.0, 293.66, 392.0), (220.0, 329.63, 440.0)], .85, .5, .35),  # la lumière monte
    3: ([(146.83, 174.61, 220.0, 246.94), (174.61, 220.0, 261.63, 349.23)], .75, .3, 0.),  # tension, puis apaisement
    4: ([(174.61, 261.63, 349.23), (130.81, 196.0, 329.63)], .7, .45, 0.),  # le marché : chaleur
    5: ([(146.83, 220.0)], .35, 0., .15),  # la vie intérieure : presque le silence
    6: ([(116.54, 174.61, 233.08, 293.66), (174.61, 220.0, 261.63)], .65, .25, 0.),  # la destinée : douceur
    7: ([(146.83,), (174.61,), (220.0,), (261.63,), (329.63,)], .6, .2, 0.),  # cinq notes, chacune à sa place
    8: ([(146.83, 220.0, 293.66, 369.99), (196.0, 293.66, 392.0, 493.88)], 1.0, .5, .4),  # la lumière partagée : plein
}
FONDU = 1.5  # s entre deux scènes


def scene(n, duree, sr):
    accords, niveau, clarte, scint = PALETTES[n]
    t = np.arange(int(duree * sr)) / sr
    sortie = np.zeros((2, t.size))
    if n == 7:  # les cinq notes entrent l'une après l'autre, de gauche à droite, et restent distinctes
        for k, (f,) in enumerate(accords):
            env = np.clip((t - .4 - k * duree / 7) / 1.2, 0, 1)
            son = env * (np.sin(2 * math.pi * f * t) + clarte * .5 * np.sin(4 * math.pi * f * t)) * .22
            sortie[0] += son * (1 - k / 4)
            sortie[1] += son * (k / 4)
    else:
        part = duree / len(accords)
        for k, accord in enumerate(accords):
            a, b = k * part - 1, (k + 1) * part + 1
            env = np.sin(np.clip((t - a) / 2, 0, 1) * math.pi / 2) ** 2 * np.sin(np.clip((b - t) / 2, 0, 1) * math.pi / 2) ** 2
            for f in accord:
                for c, ecart in enumerate((-.002, .002)):
                    sortie[c] += env * (np.sin(2 * math.pi * f * (1 + ecart) * t + c) + clarte * .5 * np.sin(4 * math.pi * f * t + .7 * c)
                                        + clarte * .25 * np.sin(6 * math.pi * f * t + c)) * .12
    if scint:
        sortie += scint * .05 * (np.sin(2 * math.pi * 880 * t) + .6 * np.sin(2 * math.pi * 1318.5 * t)) * (.5 + .5 * np.sin(2 * math.pi * .13 * t)) ** 3
    return sortie * niveau


def musique(bornes, total, sr=48000):
    """bornes : [(début, fin, n° de scène)] dans le film. Renvoie un son stéréo (2 × échantillons), crête vers -9 dBFS."""
    sortie = np.zeros((2, int(total * sr)))
    for debut, fin, n in bornes:
        a = max(0., debut - FONDU / 2)
        seg = scene(n, min(total, fin + FONDU / 2) - a, sr)
        k = np.arange(seg.shape[1]) / sr
        seg *= np.clip(k / FONDU, 0, 1) * np.clip((seg.shape[1] / sr - k) / FONDU, 0, 1)
        i = int(a * sr)
        sortie[:, i:i + seg.shape[1]] += seg[:, :sortie.shape[1] - i]
    rng, n_ir = np.random.default_rng(7), int(3.2 * sr)
    for c in (0, 1):  # réverbération, comme la nappe des capsules
        ir = rng.standard_normal(n_ir) * np.exp(-np.arange(n_ir) / sr / .95)
        taille = 1 << (sortie.shape[1] + n_ir).bit_length()
        humide = np.fft.irfft(np.fft.rfft(sortie[c], taille) * np.fft.rfft(ir, taille), taille)[:sortie.shape[1]]
        sortie[c] = .62 * sortie[c] + .38 * humide / (np.abs(humide).max() or 1) * np.abs(sortie[c]).max()
    t = np.arange(sortie.shape[1]) / sr
    sortie += souffles(t, [d for d, _, _ in bornes[1:]], sr) * .05 * np.abs(sortie).max()
    sortie *= np.clip(t / 1.5, 0, 1) * np.clip((total - t) / 3, 0, 1)
    return sortie / (np.abs(sortie).max() or 1) * .35
