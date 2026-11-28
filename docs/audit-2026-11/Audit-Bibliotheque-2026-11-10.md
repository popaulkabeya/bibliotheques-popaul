# Audit de la Bibliothèque Spirituelle — 10 novembre 2026

Orthographe, grammaire et structure de `Livres-Spirituels` : 59 textes Markdown (≈ 11,5 Mo), le catalogue de l'application et ses textes d'interface. Audit seul : **aucun fichier de la bibliothèque n'a été modifié.**

## 1. Méthode et périmètre

| Partie | Qui | Lecture |
|---|---|---|
| *Une Même Lumière* (FR) | Fable | intégrale |
| *Une Même Lumière* (EN) + parité FR/EN | Codex, puis contrôle ciblé | intégrale |
| 11 livrets et compilations publics, catalogue, interface (i18n) | Fable | intégrale |
| 7 livrets privés + catalogue privé | Fable (jamais Codex : noms réels) | intégrale |
| Recueil de Prières et Invocations | Fable | couche éditoriale intégrale ; prières citées au crible mécanique |
| 36 transcriptions historiques (≈ 8,5 Mo) | correcteur macOS + tri Fable | 2 441 mots suspects triés un à un |
| Structure de toute la bibliothèque | Codex, vérifié ensuite | catalogue, fichiers, titres, nommage |

**Limites.**
- Dans les transcriptions anciennes, le correcteur ne repère que les coquilles à une lettre d'un mot fréquent du même texte : c'est un filet, pas une relecture complète. Les graphies d'époque (étoit, sçavoir…) sont conservées volontairement.
- Les écarts de citations bibliques ont été relevés de mémoire par les agents : chacun est à vérifier contre la source avant correction.
- Hors périmètre : `Codes-du-Travail-Afrique`, `Grimoires-travail` (atelier), les PDF et EPUB (non textuels), `docs/edition-amazon` (contrôle de structure seulement).

## 2. Vue d'ensemble

| Partie | Constats | Dont haute | Qualité |
|---|---|---|---|
| *Une Même Lumière* FR | 51 | 6 | bonne, à polir avant réimpression |
| *Une Même Lumière* EN | 17 (+ 2 graphies) | 0 | bonne |
| Livrets publics + catalogue + interface | 150 | 9 | bonne ; incohérences entre livrets |
| Livret privé « Trente Jours » | 41 | 3 | bonne, structure saine |
| Autres livrets privés + catalogue privé | 102 | 1 | bonne |
| Recueil (couche éditoriale) | 58 | 1 | très propre en orthographe |
| Transcriptions : vraies fautes trouvées | 382 (+ 52 incertaines) | — | voir § 4 |
| Structure (Codex, après vérification) | 6 retenus, 4 écartés | 1 | voir § 5 |

## 3. Priorités

### Haute — à corriger en premier

1. **Application : la table des matières du Recueil fait sortir du lecteur.** Ses huit liens (`#pri-res-de-gu-rison`…) ne correspondent à aucun titre : *marked* 15 ne génère plus d'identifiants de titres. Un clic remplace l'adresse du lecteur et renvoie à l'accueil de la bibliothèque (testé dans l'appli). À corriger dans le lecteur (intercepter les liens `#…` et faire défiler jusqu'au titre) ou dans le texte.
2. ***Une Même Lumière* FR, l. 2228** : un paragraphe est collé à la balise `</p>` de la référence précédente. Le script KDP le traiterait comme du HTML brut : les astérisques de **Nirvâna** s'imprimeraient. Livre publié : à corriger avant toute nouvelle édition.
3. ***Une Même Lumière* FR, l. 9** : « Si elles aident un seul lecteur… » reprend « les guerres » de la phrase précédente. Proposition : « Si ces pages aident… ». Plus trois coquilles dans des citations (l. 308, 482, 980).
4. **« garde-en le seuil » → « gardes-en le seuil »** : Déblocage financier l. 70 et Trente Jours (9 occurrences, semaine 4).
5. **Grimoire du pape Honorius** : OCR brut jamais relu (81 fautes relevées sur un simple échantillon, passages italiens et latins très abîmés). Il faut une relecture complète contre le scan, pas une correction au cas par cas.
6. **Œuvres de Jean de la Croix** : 155 fautes d'OCR confirmées, dont 28 dans les notes latines (qualité médiocre).
7. **Arbatel (EN)** : environ 96 mots coupés en fin de ligne jamais recollés (« rea- son »). Correction mécanique possible ; la table finale (l. 660-700) est en partie illisible.
8. **Recueil** : 200 entrées sur 433 n'ont pas de bloc « Langue / Termes / Mode d'emploi » (138 d'Albert le Grand, 52 de la Bible éthiopienne, 10 autres). Les 233 blocs présents sont complets.
9. **Prières de Richesse** : ton nom réel est inséré dans des formules présentées comme citations du *Sixième Livre* (l. 260-320), alors que les autres livrets emploient « N. ». Le fichier est suivi par Git : à décider. Il contient aussi deux fautes de gravité haute (dont « gardes-fous » → « garde-fous », l. 571).
10. **Contradictions de contenu** :
    - Sept Nuits : « Programme de minuit » (l. 3) contre « 1 h du matin » (l. 338), même contradiction dans la fiche du catalogue ;
    - Six Soirs (FR et EN), déclaration du mardi, l. 108 : sujet incorrect ;
    - Trente Jours, jour 14 : lecture de Sagesse 9 passée à moitié du vouvoiement au tutoiement ; prière de la Sainte Cène recopiée aux quatre dimanches avec l'énumération de la semaine 1.
11. **Catalogue** : « Gustave Brumet » → « Brunet » (fiche `protevangile-jacques`) ; `prieres-richesse` n'a pas de date d'ajout.

### Moyenne — harmoniser

- **Coquilles d'OCR en nombre limité**, corrigeables à partir des annexes F6 : Introduction à la vie dévote (32), Arbatel (29), Combat spirituel (25), Coran (22), Tao Te King (21), Grimorium Verum (11).
- **Graphies concurrentes** : Chammaï/Shammaï, Védas/Veda, « sourate de l'Unicité/de l'Unité », signes savants (ś, ṭ) mêlés à la graphie simple (*Une Même Lumière* FR) ; Mohammed (1) contre Muhammad (11), Koran (2) contre Qur'an (116) (EN) ; « Tetragramaton » (Moïse EN, l. 255).
- **Références bibliques** : numérotation des psaumes différente selon les livrets (titre compté ou non comme verset) ; formats « 3.20 » et « 18, 19 » mêlés ; Psaume 34, 17 (numérotation anglaise) au lieu de 34, 18 dans Six Soirs.
- **Titres incohérents entre livrets et catalogue** (« Recueil des/de Prières… », « Déblocage des Finances/Financier », casse de « Six Soirs »).
- **Catalogue** : « Édition PDF » (24) contre « Version PDF » (21) ; 9 siècles sans exposant contre 48 avec « ᵉ » ; « trad. Mattison » contre « trad. Mark M. Mattison » ; deux libellés « Full text » en anglais.
- **Interface anglaise** : « Search a book » → « Search for a book », « Book sheet » → « Book details », « No book downloaded » → « No books downloaded » ; « hors-ligne » contre « hors ligne ».
- **Recueil** : 5 renvois internes qui ne mènent nulle part (« cf. entrée 1 », « glossaire de tête »…), libellés de source des *Livres de Moïse* non harmonisés (11 variantes), accords figés dans des gloses copiées (« courant » → « courants », 8 lignes).
- **Hiérarchie des titres** : plusieurs H1 par fichier et sauts H1 → H3 dans la plupart des livrets ; aucun H1 dans les Litanies. C'est surtout une affaire de lecture en table des matières dans l'appli.
- **Nommage** : les deux fichiers *Enchiridion* utilisent des tirets bas et n'ont pas de suffixe -FR.

### Basse — typographie

- Espaces ordinaires (et non insécables) avant ; : ! ? et dans « », ce qui peut renvoyer un signe seul en début de ligne dans les PDF : partout.
- Apostrophes droites et courbes mêlées dans le Recueil (1 295 droites, 170 courbes).
- « ... » au lieu de « … », capitales sans accent dans les citations Segond (Ecoute, Ame, O, A).

## 4. Transcriptions historiques

Taux de mots inconnus du correcteur (pour mille mots) et tri des mots suspects :

| Texte | Inconnus ‰ | Vraies fautes | Qualité |
|---|---|---|---|
| Grimoire d'Honorius | 206 | 81 (échantillon) | **médiocre** |
| Jean de la Croix, Œuvres | 70 | 155 | **médiocre** |
| Le Véritable Dragon rouge | 197 | 0 (22 accents douteux) | bonne, orthographe de 1850 conservée |
| Arbatel (EN) | 81 | 29 (≈ 96 césures) | correcte |
| Combat spirituel | 62 | 25 | correcte |
| Introduction à la vie dévote | 25 | 32 | correcte |
| Coran (Kazimirski) | 21 | 22 | correcte |
| Tao Te King (Julien) | 51 | 21 | correcte |
| Grimorium Verum | 94 | 11 | bonne |
| Moïse FR/EN, Clavicule, Rituel, Dogme, Secrets égyptiens, Petit Albert, Imitation, Évangiles apocryphes, Bible éthiopienne et 15 autres | 5 à 77 | 0 à 2 chacun | bonne |

Un taux élevé ne signifie pas un mauvais texte : le *Dragon rouge* et les *Livres de Moïse* doivent leur taux à l'orthographe d'époque et aux noms divins. Le détail ligne par ligne est dans les annexes F6a, F6b et F6c.

## 5. Structure (Codex), après vérification

**Retenus** : liens du Recueil (confirmé, et plus grave qu'annoncé, voir priorité 1) ; date d'ajout manquante de `prieres-richesse` ; hiérarchie des titres ; nommage des *Enchiridion* ; entités HTML résiduelles dans la Bible éthiopienne (9 lignes) ; césure conditionnelle isolée dans le *Petit Albert*.

**Écartés après contrôle** :
- « des milliers de lignes avec ſ » : 0 occurrence ;
- « blocs de code non fermés » dans Long-Lost-Friend et Secrets égyptiens : les délimiteurs sont bien appariés (6 et 10) ;
- « PDF *The Same Light* absent » : il existe (docs/ était exclu de la copie donnée à Codex) ;
- « espaces doubles » dans les livrets : ce sont des sauts de ligne Markdown voulus.

**Par conception, pas des erreurs** : volumes « galerie » ou « gravures » pointant vers un dossier (Garima, Moïse) et totaux de livres qui incluent ces images ; Markdown non catalogués déjà déclarés « édition texte en cours » dans `verify-catalog.mjs`.

## 6. Annexes

Constats ligne par ligne, avec la correction proposée :

- [F1 — Une Même Lumière FR](annexes/F1-Une-Meme-Lumiere-FR.md)
- [C2 — Une Même Lumière EN (Codex)](annexes/C2-Une-Meme-Lumiere-EN-codex.md)
- [F2 — Livrets publics, catalogue, interface](annexes/F2-Livrets-publics-catalogue-interface.md)
- [F5 — Recueil de Prières et Invocations](annexes/F5-Recueil-Prieres.md)
- [F6a — Transcriptions : grimoires](annexes/F6a-Transcriptions-grimoires.md) · [F6b — dévotion](annexes/F6b-Transcriptions-devotion.md) · [F6c — écritures](annexes/F6c-Transcriptions-ecritures.md)
- [C1 — Structure (Codex), avec note de vérification](annexes/C1-Structure-codex.md)
- [Taux de mots inconnus par texte](annexes/Correcteur-macOS-taux-mots-inconnus.tsv)
- Livrets privés (hors Git, car ils contiennent des noms réels) : `scratch/audit-2026-11-prive/F3-Trente-Jours.md` et `F4-Livrets-prives.md`
- [Journal de relecture d'Honorius](annexes/Honorius-journal-de-relecture.md)

## 7. Suivi des corrections (10 novembre 2026)

| Priorité | Fait |
|---|---|
| Liens du sommaire du Recueil (appli) | `reader.js` résout les ancres `#…` des textes (plusieurs conventions de nommage) et fait défiler jusqu'au titre ; un lien interne ne change plus l'adresse. Coquille applicative passée en `shell-v87`. |
| *Une Même Lumière*, l. 2228 et l. 9 | Paragraphe détaché de sa balise `</p>` ; « Si ces pages aident… » (et « If these pages help… » dans l'édition anglaise, même ambiguïté). Le PDF et l'EPUB KDP ne sont pas regénérés. |
| « gardes-en le seuil » | 10 occurrences corrigées (Prière du Matin, Trente Jours) ; piste audio 2 de la Prière du Matin refaite. Les PDF de ces deux livrets ne sont pas regénérés. |
| Grimoire d'Honorius | Relu contre le fac-similé, 89 pages sur 89 : 694 corrections, passages omis par l'OCR rétablis (liste des esprits, table des jours…), coquilles de l'imprimé conservées. Audio refait. **Le texte transcrit est en fait celui du *Grand Grimoire*** relié à la suite d'Honorius dans le fac-similé (p. 45-135). |
| Jean de la Croix | 155 corrections appliquées (146 par script depuis l'annexe F6b, 9 à la main) ; 5 cas incertains laissés. |
| Arbatel | 96 césures recollées ; ligne illisible de la table finale restituée par le motif d'OCR (n→o, p→e, r→t), aucun fac-similé disponible pour la confirmer. |
| Recueil : blocs manquants | 200 blocs « Langue / Termes / Mode d'emploi » rédigés à partir de chaque entrée et de son livre source : 433 entrées sur 433 en ont un. PDF (288 pages), audio et index regénérés. Le script audio ne lit plus les balises HTML. |
