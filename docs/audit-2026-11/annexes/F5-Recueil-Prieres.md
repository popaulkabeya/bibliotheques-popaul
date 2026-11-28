# Recueil-Prieres-et-Invocations/Recueil-Prieres-et-Invocations-FR.md

## Synthèse (comptes par type et gravité, motifs principaux)

Périmètre relu en entier : titres, lignes Source/Usage, 233 blocs `lang-annot`, introduction, table des matières (3 708 lignes non vides hors citations ; les lignes strictement identiques ont été lues une fois). Les 1 963 lignes de citation n'ont été passées qu'au crible mécanique.

**58 constats** (un motif répété = un constat, avec comptage).

| Type | Haute | Moyenne | Basse | Total |
|---|---|---|---|---|
| orthographe | 0 | 1 | 4 | 5 |
| grammaire | 0 | 1 | 0 | 1 |
| conjugaison | 0 | 0 | 0 | 0 |
| accord | 0 | 1 | 4 | 5 |
| ponctuation | 0 | 0 | 1 | 1 |
| typographie | 0 | 2 | 8 | 10 |
| cohérence | 0 | 10 | 20 | 30 |
| structure | 1 | 2 | 3 | 6 |
| **Total** | 1 | 17 | 40 | 58 |

Motifs principaux :

- **Structure** : 200 entrées sur 433 n'ont pas de bloc `lang-annot` (surtout Albert le Grand et Bible éthiopienne). Tout le reste est sain : 433 entrées ont titre, une seule ligne Source avec « Usage : », et une citation ; 233 div ouvertes pour 233 fermées ; les 233 blocs ont leurs trois rubriques ; les comptes de la table des matières sont exacts.
- **Cohérence** : les lignes Source des « Livres de Moïse » suivent onze formats ; les mêmes termes (Schimmusch Tehillim, Tetragrammaton, Agla, Selah, Zebaoth) sont glosés de plusieurs façons ; cinq renvois internes ne mènent nulle part (« cf. entrée précédente », « cf. entrée 1 », « glossaire de tête », « idem », « cf. ci-dessus »).
- **Typographie** : deux apostrophes mêlées (1 295 droites, 170 courbes), aucune espace insécable (2 996 ponctuations hautes, 1 742 paires de guillemets), ordinaux et points de suspension sous deux formes.
- **Orthographe et grammaire** : couche éditoriale très propre ; aucune faute de conjugaison relevée. Les seules fautes d'accord viennent d'une formule copiée (« courant » non accordé, 8 lignes ; glose au singulier pour des séries, 12 lignes).
- **Citations (crible mécanique)** : aucun « ſ », aucune ligature ﬁ/ﬂ, aucun mot coupé par un tiret, aucune espace manquante, aucun mot doublé fautif (les 10 doublons trouvés sont des « nous nous », « vous vous » et « Eli Eli » légitimes). Trois points à vérifier contre la source, marqués comme tels.

## Constats

| Ligne | Type | Gravité | Extrait fautif (12 mots max) | Correction proposée | Note |
|---|---|---|---|---|---|
| 202–7430 (200 entrées) | structure | haute | (entrée sans bloc `lang-annot`) | Ajouter le bloc aux 200 entrées, ou annoncer l'exception en introduction | 200 entrées sur 433 n'ont ni div ni les trois rubriques : Albert le Grand 138/175, Bible éthiopienne 52/58, « Cures magiques » 5 (l. 202-226), divers 5 (1694, 2239, 2292, 5435, 7430). Les 233 blocs présents sont complets, ouverts et fermés correctement. |
| 5687 | structure | moyenne | - Heure / Fréquence : le samedi | - Heure : le samedi / - Fréquence / nombre de fois : non précisé dans la source | Seul bloc (entrée l. 5672) où deux rubriques sont fusionnées ; il lui manque donc « Heure » et « Fréquence / nombre de fois ». |
| 11-18 | structure | moyenne | (#pri-res-de-gu-rison) | Vérifier les ancres au rendu ; p. ex. #1-prieres-de-guerison | Les 8 ancres de la table omettent le numéro du titre et remplacent chaque lettre accentuée par un tiret : forme que ne produit aucun générateur courant (GitHub, pandoc, python-markdown). Non vérifié au rendu. Les 8 comptes d'entrées, eux, sont exacts (113/66/35/29/24/95/41/30 = 433). |
| 460, 707 | structure | basse | ### Pour la colique | Différencier, p. ex. « Pour la colique (Tome second) » | Seul titre en double dans une même section (section 1) et dans tout le fichier. |
| 333, 563, 658, 1039, 1961, 2454, 2571, 2706, 2741, 3340 | structure | basse | *Note du livre : ces trois noms doivent toujours être prononcés…* | Choisir une seule place pour les rubriques éditoriales | 10 notes en italique placées hors citation, entre la citation et le bloc ; ailleurs (l. 81, 109, 1414, 4041…) les rubriques équivalentes sont dans la citation. |
| 1133-1168 | structure | basse | Secrets égyptiens d'Albert le Grand, Tome second | Replacer avant les entrées du Tome troisième, ou laisser si regroupement voulu (bétail) | 4 entrées « Tome second » suivent 15 entrées « Tome troisième » ; ordre des tomes rompu en fin de sous-section. |
| 1193, 2310, 3504, 6450 | cohérence | basse | ## Sources antiques (Jésus — grec/araméen) | ## Sources antiques (intitulé unique) | Quatre intitulés différents pour la même sous-section selon les sections ; les autres ## sont constants. |
| 3 | cohérence | moyenne | extraites de plusieurs ouvrages du domaine public | Compléter la liste des sources et nuancer « domaine public » | L'introduction n'annonce pas les « Sources antiques » ni plusieurs « Sources diverses » (PGM, Testament de Salomon, Abgar, Lorica, Anima Christi, médaille de saint Benoît, Sub tuum…) ; des lignes Source citent des éditions récentes (Betz 1986, l. 3507 ; Wikipédia / site du Vatican, l. 7451). |
| 27 → 5695 (120 lignes Source) | cohérence | moyenne | Septième Livre, « La Troisième Table… » | Format unique : Sixième et Septième Livres de Moïse, [partie], « [section] » | Onze libellés d'ouverture pour le même ouvrage (Schimmusch Tehillim 30, Kabbale magique 48, « Cures magiques » 14, Septième Livre 13, Appendice 12+3, Semiphoras 8, Sixième Livre 6…) ; l'ouvrage n'est nommé qu'aux l. 4206 et 5695, alors qu'Albert le Grand (175) et la Bible éthiopienne (58) le nomment toujours. |
| 37, 62, 142, 3145 | cohérence | moyenne | « Schimmusch Tehillim » … — « Emploi des Psaumes » | Une seule traduction du titre | Quatre rendus : « Emploi des Psaumes » (16), « usage des Psaumes » (13), « usage/emploi » (1), « Emploi/Usage » (1) ; la ligne Source 27 donne encore « De l'usage des Psaumes ». |
| 638, 1391, 2667, 3582, 3830, 5716 | cohérence | moyenne | « Tetragrammaton » (hébreu) — « le Nom à quatre lettres » | « Tetragrammaton » (grec) — « [nom] de quatre lettres », YHWH | Langue attribuée : grec/latin (8), grec (4), grec/hébreu (3), hébreu (1) ; quatre traductions différentes. Le mot est grec. |
| 3096, 3638, 3800, 4219, 4415 | cohérence | moyenne | « Agla » (hébreu) — acronyme kabbalistique | Donner partout « Tu es puissant à jamais, Seigneur » | Traduit dans 4 entrées, laissé sans traduction dans 4 autres (3638, 3773, 4415, 4507). |
| 638 | cohérence | moyenne | « Tetragramatum » (grec/hébreu) — cf. entrée précédente | Supprimer le renvoi et donner la glose | Renvoi sans objet : aucune entrée précédente ne glose ce terme (première occurrence du fichier). |
| 2462 | cohérence | moyenne | cf. ci-dessus, « le Nom explicite » | « le Nom explicite » (hébreu Shem ha-Mephorash) | Formule répétée 7 fois (2462, 5558, 5600, 5630, 5659, 5683, 6772) ; à la l. 2462 rien ne précède, l'explication n'arrive qu'aux l. 4472 et 6748. |
| 4415 | cohérence | moyenne | acronyme kabbalistique, cf. entrée 1 | cf. « Conjuration du Premier Mystère » | Les entrées ne sont pas numérotées ; renvoi inexploitable. |
| 4358 | cohérence | moyenne | selon le glossaire de tête du recueil | Supprimer la mention | Le recueil n'a pas de glossaire de tête. |
| 3411 | cohérence | moyenne | *Source : idem — texte complet publié par ordre du pape | Répéter la référence complète | Première entrée de sa sous-section : « idem » renvoie à la l. 2240, 1 170 lignes plus haut, dans une autre section. |
| 5611 | grammaire | moyenne | sauf mention générale « avant le lever du soleil » absente ici | - Heure : non précisé dans la source | Phrase contradictoire (une exception « absente ici ») avec un renvoi vague « (voir Psaumes) ». |
| 609, 666, 792, 1804, 1850, 2666, 2672, 2689 | accord | moyenne | noms/mots magiques sans traduction attestée, courant dans la tradition | courants (courante après « formule magique », l. 609) | Formule copiée du singulier « nom/mot magique…, courant » sans accord ; 16 autres occurrences portent bien « courants ». |
| 2993, 4798, 4870, 4894, 4917, 4963, 4986, 5046, 5099, 5123, 6699, 6725 | accord | basse | « Orum, Bolectu, Ubajom » — nom/mot magique … courant | noms/mots magiques … courants | 12 lignes où une série de plusieurs noms est glosée au singulier. |
| 43 (motif) | accord | basse | - Heure : non précisé dans la source | non précisée (Heure, Fréquence), ou garder le neutre partout | « non précisé » invariable après deux rubriques féminines : Heure (189 fois), Fréquence (163 fois). Tolérable comme neutre ; à trancher une fois. |
| 8210 | accord | basse | des quatorze stations « marqués par autant de tableaux | Reformuler pour que la citation s'accorde, ou citer le nom d'origine | Accord rompu par le raccord entre la phrase éditoriale et la citation de la source. |
| 7819 | accord | basse | « Oraison à Jésus-Christ crucifié, tiré de la Figure | tirée | Titre cité : vérifier contre la source avant de corriger. |
| 1611 | ponctuation | basse | lieu nommé dans Genèse XXXII, le texte l'associe | Genèse XXXII ; le texte l'associe | Deux propositions indépendantes séparées par une simple virgule. |
| 7356 | orthographe | basse | sainte Brigitte de Suède (Bridget † 1373) | († 1373) | Forme anglaise du prénom dans une parenthèse française. |
| 1222 | orthographe | basse | ### Ephphata — Jésus guérit un sourd-bègue | Ephphatha | Le bloc de la même entrée (l. 1234) et la l. 527 écrivent « Ephphatha » ; la l. 1241 écrit encore « Effeta ». |
| 2556 | orthographe | basse | lettre du bohémien de Koenigsberg | Kœnigsberg (ou Königsberg) | Digramme non ligaturé, alors que « œ » est partout ligaturé ailleurs. |
| 27 → 5266 (motif) | typographie | moyenne | Casque de Moïse et d’Aaron (formule) | Une seule apostrophe dans tout le fichier | Couche éditoriale : 1 295 apostrophes droites, 170 courbes ; les courbes ne figurent que dans 40 titres et 82 lignes Source des parties « Moïse », dont les blocs sont en apostrophes droites. Citations : 1 634 droites, 290 courbes. |
| tout le fichier (motif) | typographie | moyenne | Usage : guérir … ; « usage des Psaumes » | Espace insécable (fine avant ; ! ?) et dans les guillemets | Aucune espace insécable dans le fichier : 2 996 ponctuations hautes et 1 742 paires de guillemets tiennent par une espace ordinaire, d'où risque de signe rejeté en début de ligne au PDF. |
| 1617, 2293, 5455, 5559, 6275, 8348 (motif) | typographie | basse | 91e psaume / 3ᵉ Semiphoras / IVe siècle | Un seul procédé pour les ordinaux | 44 ordinaux avec « e » sur la ligne (IVe, 4e, 91e) contre 32 avec exposant Unicode (VIᵉ, 2ᵉ, 1ᵉʳ, 1ʳᵉ). |
| 1260, 3046, 5440 (motif) | typographie | basse | « Concede... perpetuâ mentis… gaudere... » | Points de suspension « … » et « […] » partout | 18 « ... » contre 23 « … » ; 7 « [...] » contre 2 « […] » dans la couche éditoriale (13 « [...] » dans les citations). |
| 3469 | typographie | basse | "Essai sur l'origine, la signification et les privilèges | « Essai sur l'origine… » | Seule paire de guillemets droits du fichier. |
| 7475, 7553, 6453 | typographie | basse | 3000 jours d'indulgence / environ 15h / ~55 apr. J.-C. | 3 000 jours / 15 h / vers 55 apr. J.-C. | Séparateur de milliers, espace avant « h », tilde. |
| 2240, 3411 | typographie | basse | par S.S. Léon XIII | S. S. Léon XIII | Abréviation sans espace, deux occurrences. |
| 1279, 2313, 2366, 6478 (motif) | typographie | basse | Kabbale magique (Weimar, 1595), « Casque de Moïse » | Marquer tous les titres d'ouvrages de la même façon | Titres tantôt entre guillemets (« Cures magiques », « Paraphrase des litanies… »), tantôt nus (Kabbale magique, Schimmusch Tehillim, Histoire ecclésiastique, Jewish Magic and Superstition, Philocalie). |
| 322-323, 407 | typographie | basse | † † † = 3 signes de croix à faire | trois signes de croix | Chiffre dans une ligne, lettres dans la suivante du même bloc. |
| 39, 119, 144, 3147 | cohérence | basse | « Selah » (hébreu) — sens débattu, sans traduction consensuelle | Une seule glose | Trois formulations : « terme liturgique des Psaumes, sens incertain » (14), « sens débattu, sans traduction consensuelle » (10), mélange des deux (1). |
| 3091, 3610, 3690, 4217 | cohérence | basse | « Zebaoth » (hébreu) — « [Seigneur] des armées » | « (Seigneur) des Armées » partout | « des Armées » (8), « [Seigneur] des armées » (au moins 6), « (Seigneur) des Armées » (2) : crochets, parenthèses et majuscule varient. |
| 4472, 5724, 6748, 6749 | cohérence | basse | « Shem ha-Meforash », « le Nom explicite/détaillé » | Shem ha-Mephorash, « le Nom explicite » | Trois graphies (ha-Meforash, ha-Mephorash, HaMephorash) et trois gloses (explicite/glorieux, explicite/détaillé, explicite/ineffable). |
| 1395, 3094, 4222 ; 90, 2669, 4355 ; 689, 1088 ; 871, 1143 | cohérence | basse | « Messias » (grec/latin) — forme latinisée de « Messie » | Fixer une glose par terme récurrent | Même terme glosé différemment : Messias (4 formulations), Jehovah/Jehova (6), Probatum (2), Credo (2), Adonai (« Seigneur » / « mon Seigneur »). |
| 937, 1849, 1920, 2607, 2805 | cohérence | basse | SATOR AREPO… — sens débattu, cf. entrée « L'art d'éteindre… » | Une glose de référence, un seul renvoi | Trois gloses longues différentes du carré SATOR et deux renvois croisés vers deux entrées différentes (918 et 2592). |
| 118, 527, 1551, 2675, 4414 | cohérence | basse | Exode III, 14 / Marc (7:34) / Exode 20, 5 | Un seul style, p. ex. « Exode 3, 14 » | Trois notations des références bibliques : chiffres romains (6), « chapitre, verset » (majoritaire), « chapitre:verset » (3 : l. 527, 2675, 4414). |
| 43, 1296, 3649 (motif) | cohérence | basse | - Rituel : non précisé au-delà de la formule elle-même | non précisé dans la source | « non précisé dans la source » 545 fois ; variantes : « non précisé » seul (7), « dans les sources » (1), « au-delà de la formule elle-même » (11), « davantage », « autrement ». |
| 253, 312, 1977, 2842, 4183 (motif) | cohérence | basse | **Langue(s) détectée(s) :** Latin | latin (minuscule) | 24 lignes « Langue(s) » sur 233 commencent par une majuscule (« Latin » 12 fois contre « latin » 6 fois) ; séparateurs « + », « / », « ; », « , » mêlés. |
| 257, 316, 1053, 1944, 2846 (motif) | cohérence | basse | nom/mot magique sans traduction attestée, courant dans la tradition populaire. | Sans point final, comme les 1 557 autres | 41 items de liste sur 1 598 se terminent par un point, presque tous dans les blocs « Albert le Grand ». |
| 1594, 1609, 1635 | cohérence | basse | Rabbi Moses fils de Nochman, Ramban | Rabbi Moïse fils de Nachman | La ligne Source et les deux blocs n'écrivent pas le nom de la même façon. |
| 7535, 7539 | cohérence | basse | ### Éloï, Éloï, lama sabachthani | lema (ou « lama » dans la translittération) | Le titre écrit « lama », la translittération citée dans l'entrée « lema ». |
| 419, 2574, 2829 | cohérence | basse | Un bon moyen d'arrêter un voleur (les trois lis) | les trois lys | « lys » aux l. 419 et 2829 pour le même motif, « lis » à la l. 2574 (et « fleur de lis », l. 7329). |
| 5798 | cohérence | basse | les bénédictions d'Adam, Enoch, Noé et Sem | Hénoch | Seule occurrence de « Enoch » ; partout ailleurs « Hénoch ». |
| 2250, 7431 | cohérence | basse | Bible Crampon 1923 (chanoine Augustin Crampon), Wikisource | La Sainte Bible, trad. de l'abbé Augustin Crampon (éd. 1923) | Même source décrite de deux façons, avec deux titres ecclésiastiques différents. |
| 3, 7355, 7356 | cohérence | basse | Quinze Oraisons de Sainte Brigitte | sainte Brigitte | « Sainte » avec majuscule dans l'introduction et le titre, minuscule dans la ligne Source ; « saint Michel Archange » en minuscule dans la même phrase d'introduction. |
| 7673, 8348, 8371 | cohérence | basse | ### Prière à la 4e station : Jésus rencontre sa Mère | quatrième station | Titres de la section 8 : ordinaux en lettres (onzième, seizième, dix-huitième) puis en chiffres (4e, 14e). |
| 8522, 8537 | cohérence | basse | Tibi se cor meum totum subjicit, Quia te contemplans | Aligner la glose sur la citation | La citation porte un point après « subjicit » ; la reprise dans le bloc porte une virgule. |
| 867 | cohérence | basse | « sweeny » du titre est anglais et n'est pas signalé | Ajouter « sweeny » aux termes, ou supprimer la remarque | Remarque de travail laissée dans la ligne « Langue(s) » ; « sweeny » et « haish » restent non traduits dans 6 titres (287, 293, 305, 739, 860). |
| 5518 | cohérence | basse | « Tabellae Rabellinae » (latin, titre) — « Tablettes rabbiniques » | sens incertain (« Rabellinae » n'est pas « rabbinicae ») | Traduction donnée comme sûre pour un mot qui n'est pas attesté ; à vérifier. |
| 8252, 8291 | orthographe | moyenne | « Par les plaies vous souffrîtes avec tant d'amour pour vous | citation : vérifier contre la source (« que vous souffrîtes… pour nous » ?) | Phrase grammaticalement bancale dans la citation, recopiée telle quelle dans le bloc. |
| 927-928 | orthographe | basse | USMmateronnyfSbabe2 | citation : vérifier contre la source | Chiffre dans un mot et alternance min./maj. ; chaîne magique, peut être conforme à l'original. |
| 3477, 3479 | typographie | basse | sunt mala quæ libas … concede, quaesumus … praesentia | citation : vérifier contre la source | « æ » ligaturé dans la formule de la médaille, « ae » dans l'oraison voisine ; idem « praesidium » (6428) contre « animæ » (8442). |
