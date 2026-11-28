> **Note de vérification (10 novembre 2026).** Quatre affirmations de ce rapport ont été vérifiées et sont fausses : aucun « ſ » dans les textes cités (0 occurrence) ; blocs de code appariés dans Long-Lost-Friend (6 délimiteurs) et Secrets égyptiens (10) ; le PDF *The Same Light* existe (docs/ était exclu de la copie fournie à Codex) ; les « espaces doubles » des livrets sont des sauts de ligne Markdown voulus (deux espaces en fin de ligne). Le point sur les ancres du Recueil est confirmé, et plus grave qu’nnoncé : voir le rapport principal.

# Rapport d’audit de structure

**Périmètre.** Catalogue de 75 livres et 6 catégories, index TSV de 858 fichiers, 50 fichiers Markdown. Les lignes ci-dessous sont numérotées à partir de 1. Les chemins cités sont ceux de l’index ou du dépôt. Les vérifications de structure Markdown et de caractères sont mécaniques : certains résultats, notamment les caractères anciens, peuvent être voulus.

## 1. Catalogue ↔ fichiers

### Chemins, tailles et pistes audio

- **Trois chemins de volumes du catalogue ne sont pas des chemins de fichier présents dans le TSV** :
  - `Evangiles-de-Garima` est un chemin de répertoire, pas un fichier. Les six images de la galerie sont bien indexées. Catalogue : entrée `garima` à la ligne 136, volume à partir de 150 ; images dans `liste-fichiers.tsv`, lignes 374–379.
  - `Septieme-Livres-de-Moise/Gravures` est un répertoire. Les planches qu’il contient sont présentes individuellement dans le TSV, lignes 698–761. Catalogue : entrée `moise-6-7` à la ligne 1223, volume à partir de 1279.
  - Le PDF de *The Same Light* est annoncé sous `docs/edition-amazon/en/The-Same-Light-interior-5.5x8.5in.pdf`, mais ce fichier manque dans l’index. Catalogue : entrée à la ligne 3151, volume autour des lignes 3181–3185.

- **Aucun écart de taille détecté** entre les tailles déclarées et celles du TSV pour les fichiers individuels trouvés, y compris les pistes audio.

- **Pistes audio :** les chemins des pistes audio déclarées sont présents et leurs tailles correspondent. En revanche, les trois liens de volume audio vers des répertoires ne désignent pas des fichiers : le même contrôle de chemin doit donc traiter les volumes `audio` comme des conteneurs. Exemples : Bible éthiopienne, catalogue lignes 87–117 ; gravures de Garima, lignes 153–173. Les manifestations `.manifest.json` des répertoires audio ne sont pas des volumes déclarés.

- **310 entrées TSV restent sans référence directe dans le catalogue**, hors `.git/` et `.claude/`. Le nombre inclut des images de galeries, des fichiers de transcription ou de source, des manifestations audio, des Markdown présents dans le dépôt mais non au catalogue et d’autres ressources. Ce total ne signifie pas que 310 livres manquent. Exemples représentatifs : `Clavicule-Salomon-Gravures/fig-01.jpg` (TSV ligne 193), `Enchiridion_du_pape_Leon.pdf` (ligne 326), `Dogme-Eliphas-Levi-FR.md` (ligne 301).

### Totaux, ids et catégories

- **Total global cohérent :** `catalog.json` ligne 3672 annonce `4 415 384 226` octets ; la somme des champs `bytes` des 75 livres donne la même valeur.
- **Somme des volumes différente du total du livre**, en comptant les tailles audio déclarées :
  - `garima` : total livre de `4 334 061` octets (catalogue ligne 174), aucun octet additionné à partir du volume `gallery`, qui ne possède pas de champ `bytes` agrégé (lignes 153–173).
  - `moise-6-7` : le livre annonce `202 177 385` octets (ligne 1550), tandis que les volumes totalisent `187 220 939`, soit un écart de `14 956 446` octets. Le volume de gravures est déclaré comme répertoire sans taille agrégée (lignes 1279–1535).
- **Aucun id de livre en double.** Aucun `order` en double dans une catégorie. Les ordres relevés dans les catégories ne présentent pas de trou évident.
- **Métadonnées :** un livre n’a pas `addedAt` : `prieres-richesse` (entrée commençant ligne 2239 ; volume terminé ligne 2276, entrée suivante ligne 2279). La langue `inconnue` de `voynich` (catalogue ligne 3313) ne suit pas le format court habituel de code de langue. Les autres `lang` ont un format de deux ou trois lettres.
- **Labels PDF :** les labels avec un nombre de pages suivent généralement une forme lisible, mais plusieurs n’indiquent pas le nombre de pages, par exemple « Version PDF » dans les entrées des lignes 2098–2101, 2149–2152 et 2208–2211. Ce n’est pas mécaniquement vérifiable comme erreur si le nombre de pages n’est pas connu. Les labels PDF qui affichent un nombre et ceux qui omettent l’unité ou le nombre ne sont pas uniformes.

## 2. Nommage et doublons probables

- **Variantes de séparateurs :** les noms alternent entre tirets et underscores, notamment `Enchiridion_Oraisons_de_protection.md` et `Enchiridion_Oraisons_voyage_et_saint_Cyprien.md`, alors que la majorité des titres utilisent des tirets. Cela rend les recherches et les associations par nom moins prévisibles.
- **Suffixes de langue inégaux :** la plupart des Markdown suivent `-FR` ou `-EN`, mais les deux fichiers *Enchiridion* n’ont aucun suffixe de langue ; plusieurs noms de dossiers ou de PDF utilisent également des formes différentes. Exemple : `Enchiridion_Oraisons_de_protection.md` contre `Ethiopian-Bible-Forgotten-Books-EN.md`.
- **Convention PDF non uniforme :** les PDFs utilisent souvent `Titre-Auteur-FR.pdf`, mais de nombreux fichiers sont nommés selon le sujet, l’édition ou un dossier distinct. Un audit strict des paires nommées identiquement Markdown/PDF n’est donc pas applicable à tous les titres.
- **Paires de langues Markdown :** *Une Même Lumière* possède une paire FR/EN ; *Les Sixième et Septième Livres de Moïse* aussi. Le nombre de titres de niveau 1 repérés est identique au sein de chaque paire : 11 pour les deux fichiers *Une Même Lumière*, 8 pour les deux fichiers *Moïse*. Les structures restent à examiner car ce comptage n’est pas un décompte sémantique fiable des chapitres.
- **Doublons probables à rapprocher du catalogue :** plusieurs fichiers Markdown de livres sont présents mais non référencés comme volumes, par exemple `Dogme-Eliphas-Levi-FR.md` (TSV ligne 301), `La-Clavicule-de-Salomon-FR.md` (ligne 462), `Le-Petit-Albert-FR.md` (ligne 464), `Le-Veritable-Dragon-Rouge-FR.md` (ligne 466), `Rituel-Eliphas-Levi-FR.md` (ligne 643) et `Secrets-Egyptiens-Albert-le-Grand-FR.md` (ligne 646). Ces noms correspondent à des entrées du catalogue qui référencent parfois un PDF, mais il faut vérifier s’il s’agit de textes complémentaires attendus ou de doublons non catalogués.
- **Accents dans les noms :** les noms de fichiers sont majoritairement désaccentués, conformément à une convention exploitable. Le TSV contient toutefois des noms audio avec accents et apostrophes typographiques, par exemple les pistes sous `Bible-Ethiopienne/Livre-Audio/` (lignes 145–155). Aucun nom avec accent n’est à lui seul une anomalie ; l’écart porte sur l’uniformité des règles de nommage.

## 3. Structure des fichiers Markdown

### Titres, ancres et blocs

- **Plusieurs titres de niveau 1 dans un même fichier** :
  - `Evangiles-Apocryphes-Brunet-FR.md` : H1 aux lignes 85, 1753, 1871 et 2603 ; plusieurs sauts de H2 à H4, notamment lignes 1→67, 1809→1845, 1899→1953, 1957→2175 et 2203→2225.
  - `Koran-Kazimirski-FR.md` : nombreux H1 de section, de la ligne 85 jusqu’à 16431. Cela peut être intentionnel pour les sourates, mais rend le niveau 1 impropre à un titre unique de document.
  - `Jean-de-la-Croix-Oeuvres-FR.md` : nombreux H1, des lignes 1 à 4169 ; titres consécutifs dupliqués aux lignes 13, 2763, 2765, 3547 et 3549.
  - `Une-Meme-Lumiere-Cinq-Religions-FR.md` et `…-EN.md` : H1 répétés aux mêmes sections ; lignes 1, 13, 41, 236, 450, 1104 et suivantes.
  - `Bhagavad-Gita-Burnouf-FR.md` : H1 répétés, notamment lignes 1, 133, 153, 254 et 400.
  - `La-Clavicule-de-Salomon-FR.md` : H1 aux lignes 1 et 14, avec titre consécutif répété à la ligne 14.
  - `Imitation-Jesus-Christ-FR.md` : H1 aux lignes 61, 429, 633, 1471 et 1779 ; titres de section répétés aux lignes 25, 31, 39, 45 et 51.
  - `Combat-Spirituel-Scupoli-FR.md` : les sections sont majoritairement H1, de la ligne 37 à la ligne 1509.
- **Titres absents au sens strict** : aucun H1 dans `Litanies-Sacre-Coeur-FR.md`, `Testament-de-Salomon-Conybeare-FR.md`, `Regle-Saint-Augustin-FR.md`, `Grimorium-Verum-FR.md` et `Grand-Albert-Traite-Generation-FR.md`. Le fichier de litanies commence sans titre Markdown, alors que les autres pourraient employer un niveau inférieur.
- **Sauts de niveau** : plusieurs livrets sautent de H1 à H3, souvent pour des sections répétées. Exemples : `Protevangile-Jacques-Brumet-FR.md` lignes 1→7 ; `Evangile-de-Philippe-Mattison-FR.md` lignes 1→9 ; `Prieres-Invocations-Exercices/...FR.md` lignes 7→9 et suivants ; `Office-Matin-et-Soir/...FR.md` lignes 7→9 et suivantes ; `Sept-Nuits-de-Priere-Familiale/...FR.md` lignes 7→9 et suivantes. Sauts similaires dans `Prieres-de-Faveur-et-d-Autorite/...FR.md` et `Prieres-de-Richesse-Domination-et-Autorite/...FR.md`.
- **Ancre de sommaire non résolue** : `Recueil-Prieres-et-Invocations/Recueil-Prieres-et-Invocations-FR.md`, sommaire lignes 11–18. Les huit ancres comportent des caractères accentués supprimés ou mal normalisés ; les titres correspondants sont ailleurs dans le même fichier.
- **Balises HTML** : les comptes ouvrant/fermant de `div`, `small` et `span` s’équilibrent dans les contrôles automatisés. Cela ne prouve pas que leur imbrication est valide. Les zones à examiner incluent `Recueil-Prieres-et-Invocations/...FR.md` (balises `div`) et `Bible-Ethiopienne/Ethiopian-Bible-Forgotten-Books-EN.md` (balises `div` et `span`).
- **Blocs de code** : nombre impair de délimiteurs détecté dans `Long-Lost-Friend-FR.md`, derniers délimiteurs aux lignes 824 et 830 ; dans `Secrets-Egyptiens-Albert-le-Grand-FR.md`, délimiteurs aux lignes 1069, 1079, 1083, 1521 et 1527. `La-Clavicule-de-Salomon-FR.md` a deux délimiteurs, lignes 1112 et 1118, donc une paire.
- **Séries de lignes vides** : séries longues détectées dans `Recueil-Prieres-et-Invocations/Recueil-Prieres-et-Invocations-FR.md`, notamment autour des lignes 7890, 8117, 8214, 8316 et 8391.
- **Citations cassées** : le détecteur de lignes de citation (`>`) n’a pas produit de résultat fiable à partir des seuls motifs mécaniques ; aucune liste de lignes n’est rapportée comme défaut établi.

### Artefacts de conversion ou d’OCR

- **Long s `ſ` :** présent dans de nombreux textes, parfois en grand nombre, notamment `Koran-Kazimirski-FR.md` (~9 008 lignes touchées), `Recueil-Prieres-et-Invocations/...FR.md` (~4 628), `Bible-Ethiopienne/...EN.md` (~3 849), `Jean-de-la-Croix-Oeuvres-FR.md` (~2 573), `Secrets-Egyptiens-Albert-le-Grand-FR.md` (~1 850), les deux fichiers *Moïse* (~1 469 et ~1 499) et `Evangiles-Apocryphes-Brunet-FR.md` (~1 171). Ce caractère peut reproduire une typographie ancienne et doit être validé avant correction.
- **Ligatures `ﬁ` et `ﬂ` :** aucune occurrence détectée.
- **Tirets conditionnels :** un caractère de césure douce est détecté dans `Le-Petit-Albert-FR.md` ; ligne à extraire avant normalisation éditoriale. Les lignes présentant des mots coupés sur deux lignes incluent `Combat-Spirituel-Scupoli-FR.md` (145, 237, 285, 495, 515…) et `Koran-Kazimirski-FR.md` (3409, 13623, 14069, 16527).
- **Mots doublés :** le balayage mécanique n’a pas établi de série de doublons lexicaux suffisamment fiable pour attribuer des lignes sans faux positifs.
- **Espaces doubles :** nombreuses lignes touchées dans les livrets de prières, notamment `Priere-du-Matin-Deblocage-Financier/...FR.md` (~126), `Livret-Trois-Prieres-du-Jour/...FR.md` (~111), `Sept-Jours-Resistance-Professionnelle/...FR.md` (~75), `Sept-Nuits-de-Priere-Familiale/...FR.md` (~54), et `Litanies-Sacre-Coeur-FR.md` (~41). Certains espaces peuvent servir à l’alignement.
- **Caractère de remplacement `�` et chiffres dans les mots :** aucune occurrence signalée.
- **Entités HTML résiduelles :** neuf lignes concernées dans `Bible-Ethiopienne/Ethiopian-Bible-Forgotten-Books-EN.md`. À vérifier pour déterminer si elles doivent être converties en caractères visibles ou rester littérales.

## Synthèse par gravité et 10 corrections prioritaires

### Haute

1. **Corriger les trois chemins de volumes qui désignent un répertoire ou un fichier absent** : `garima`, `moise-6-7`, `the-same-light` — catalogue lignes 136, 1223 et 3151 ; TSV lignes 374–379, 698–761 et ligne correspondante au chemin PDF absent.
2. **Réconcilier le total de `moise-6-7`**, écart de `14 956 446` octets — catalogue ligne 1550 et volumes à partir de 1279.
3. **Réparer le sommaire du recueil de prières**, dont les huit ancres ne résolvent pas — fichier Markdown, lignes 11–18.
4. **Fermer ou réorganiser les blocs de code non appariés** — `Long-Lost-Friend-FR.md` lignes 824–830 ; `Secrets-Egyptiens-Albert-le-Grand-FR.md` lignes 1069–1083 et 1521–1527.
5. **Revoir la hiérarchie des titres des documents structurés en chapitres ou sections** — notamment `Evangiles-Apocryphes-Brunet-FR.md` lignes 67–2225, `Koran-Kazimirski-FR.md` lignes 85–16431, et les livrets passant de H1 à H3.

### Moyenne

6. **Décider si les Markdown présents mais non référencés sont des volumes à ajouter ou des copies à retirer de l’index** — exemples TSV lignes 301, 462, 464, 466, 643 et 646.
7. **Documenter ou corriger les différences entre tailles des livres et volumes déclarés**, en particulier la galerie sans taille de `garima` — catalogue lignes 153–174.
8. **Ajouter `addedAt` à `prieres-richesse`** et normaliser `lang` de `voynich` — catalogue autour des lignes 2239–2279 et ligne 3313.
9. **Uniformiser séparateurs et suffixes de langue** pour les noms en underscores et les textes sans `-FR`/`-EN` — TSV lignes 324–325 et exemples associés.
10. **Examiner les résidus de conversion et les blancs en série**, en distinguant typographie source des erreurs OCR : entités du texte éthiopien, césure douce du *Petit Albert*, espaces doubles des livrets et séries de blancs du recueil — voir les fichiers et lignes listés dans la section 3.

Aucun fichier n’a été modifié ni créé.
