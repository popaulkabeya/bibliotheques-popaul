# Une-Meme-Lumiere-Cinq-Religions-FR.md

Fichier lu en entier (2 517 lignes, 199 220 octets). Aucun fichier de la bibliothèque n'a été modifié.
Les comptages viennent de recherches par expressions régulières sur le fichier source. Le script de fabrication (`scripts/build-une-meme-lumiere-kdp.py`) a été consulté en lecture seule pour savoir ce que la mise en pages corrige ou non.

## Synthèse

**51 constats** (un motif répété = un seul constat, avec comptage).

| Type | Haute | Moyenne | Basse | Total |
|---|---|---|---|---|
| orthographe | 1 | 2 | 1 | 4 |
| grammaire | 1 | 2 | 1 | 4 |
| conjugaison | 0 | 0 | 0 | 0 |
| accord | 1 | 2 | 0 | 3 |
| ponctuation | 1 | 2 | 7 | 10 |
| typographie | 0 | 3 | 4 | 7 |
| cohérence | 1 | 6 | 12 | 19 |
| structure | 1 | 0 | 3 | 4 |
| **Total** | **6** | **17** | **28** | **51** |

Le texte de l'auteur est très propre : aucune faute de conjugaison, presque aucune faute d'orthographe hors citations. Les problèmes se concentrent sur cinq motifs.

1. **Un accident de structure** (l. 2228) : un paragraphe est collé sur la même ligne que la balise `</p>` d'une référence. À la fabrication, il perd son gras et laisse des astérisques visibles autour de « Nirvâna ».
2. **Coquilles dans les citations** (l. 308, 482, 980, 188, 430, 736, 592) : traits d'union, ponctuation ou mots altérés, à vérifier contre la source. Les notes des l. 2500 et 2507 disent que les transcriptions ont été relues et corrigées ; ces cas ont échappé.
3. **Translittérations et noms propres écrits de plusieurs façons** : Shammaï / Chammaï à deux lignes d'écart, Veda / Védas, sourate de l'Unité / de l'Unicité, diacritiques savants (ś, ṭ, ñ) mêlés à la graphie simplifiée (sh), Bhikkhus / bhikkhus.
4. **Typographie héritée des sources numériques** : la ponctuation haute est collée au mot dans toutes les citations de Segond (84 signes sur 42 lignes) alors qu'elle est espacée partout ailleurs (870 signes) ; 8 majuscules sans accent (Ecoute, Eloigne, Ame, O, A) ; 1 833 apostrophes droites, que le script ne convertit que pour l'édition anglaise.
5. **Citations retouchées dans les synthèses** : une douzaine de fragments entre guillemets ne reproduisent pas exactement le texte cité plus haut, alors que l'avant-propos (l. 23) pose qu'« une citation retouchée n'est plus une citation ».

Points vérifiés sans constat : balises HTML équilibrées (19 `div`, 312 `p`, 58 `sup`, 3 `em`, 2 `span`) ; numérotation des thèmes 1 à 18 continue ; renvois internes aux chapitres (l. 2298, 2348, 2372, 2382, 2392, 2398) exacts ; guillemets « » appariés (278/278) ; aucune double espace, aucun « ... » à trois points, ligatures œ partout.

## Constats

| Ligne | Type | Gravité | Extrait fautif (12 mots max) | Correction proposée | Note |
|---|---|---|---|---|---|
| 2228 | structure | haute | `…d'après Warren, 1896</p> Les dieux existent dans la cosmologie` | Passer à la ligne après `</p>`, laisser une ligne vide, puis le paragraphe « Les dieux existent… » | Seul cas du fichier. Le paragraphe est traité comme HTML brut : `**Nirvâna**` devient `*<em>Nirvâna</em>*` (astérisques visibles) et le texte reste accolé à la référence. |
| 9 | grammaire | haute | « Si elles aident un seul lecteur à regarder son voisin » | « Si ces pages aident un seul lecteur… » | « elles » reprend grammaticalement « Les guerres » de la phrase précédente : contresens possible, dès la première page. |
| 308 | orthographe | haute | « Bien-aimés, aimons nous les uns les autres; » | « aimons-nous » | Citation (1 Jean 4, 7, Segond) : vérifier contre la source. Trait d'union manquant. |
| 980 | accord | haute | « celui qui traite cette religion de mensonger ? » | « de mensonge » | Citation (Coran 107, 1, Kazimirski) : vérifier contre la source. « mensonger » ne s'accorde avec rien. |
| 482 | ponctuation | haute | « dans le pays d'Égypte je suis l'Éternel votre Dieu » | « d'Égypte : je suis l'Éternel… » | Citation (Lévitique 19, 34) : vérifier contre la source. Ponctuation manquante ; comparer l. 476 et 1028 (« : je suis l'Éternel »). |
| 1448 | cohérence | haute | « l'école de Chammaï […] l'école de Chammaï en premier » | « Shammaï » (2 fois) | Traduction de travail. « Shammaï » l. 488 (2 fois) et l. 1446, deux lignes plus haut. |
| 188 | ponctuation | moyenne | « Qui a créé l'homme de sang coagulé ? » | Point final à la place du point d'interrogation | Citation (Coran 96, 2) : vérifier contre la source. La phrase n'est pas une question. |
| 430 | ponctuation | moyenne | « l'huile d'un arbre béni d'un olivier qui n'est » | « d'un arbre béni, d'un olivier » | Citation (Coran 24, 35) : vérifier contre la source. Virgule probablement perdue. |
| 736 | orthographe | moyenne | « il a été dit: œil pour œil, et dent » | « Œil pour œil » | Citation (Matthieu 5, 38) : vérifier. Majuscule perdue en rétablissant la ligature (voir note l. 2500) ; les autres paroles rapportées par Segond gardent la majuscule. |
| 592 | orthographe | moyenne | « ADONAÏ est l'Être éternel, tout puissant, clément » | « tout-puissant » | Citation (Exode 34, 6) : vérifier contre la source. « tout-puissant » avec trait d'union l. 1842. |
| 128 | typographie | moyenne | « Eloigne-toi de ton pays » | « Éloigne-toi » ; de même Écoute, Âme, Ô, À | Motif : 8 majuscules sans accent dans les citations — l. 128 (Eloigne), 268 et 298 (Ecoute), 800 (Ame), 1186 et 1676 (O), 2074 (A ceux), 1492 (PAIX A VOUS). Les mêmes sources donnent ailleurs Éternel, Égypte, Ô (l. 1196, 1390), À (l. 1394), Écoute (l. 2454). |
| 790 | cohérence | moyenne | « le pardon est les Védas, le pardon est la Révélation » | « les Veda » | Traduction de travail. « Veda » invariable et sans accent 22 fois ailleurs. |
| 2210 | cohérence | moyenne | « la sourate de l'Unicité le disent avec la même force » | « la sourate de l'Unité » | « sourate de l'Unité » l. 314 et 338. |
| 254 | cohérence | moyenne | « ô Śvetaketu, tu es Cela » | Choisir une seule translittération : Shvetaketu, Îshâ, Anushâsana, Shânti, Mahâsatipatthâna | Motif : 20 signes savants (ś, Ś, ṭ, ñ) sur 16 lignes (254, 464, 586, 684, 690, 796, 1160, 1228, 1232, 1584, 1776, 1894, 2465, 2468, 2471, 2490) face à la graphie simplifiée partout ailleurs (Shankara, Shiva, Shruti, kshamâ, Anguttara). Vérifier aussi que la police d'impression contient ś et ṭ. |
| 1868 | accord | moyenne | « plaisir et douleur « ne sont point éternels » (Gîtâ) » | Sortir l'accord des guillemets, ou citer « ne sont point éternelles » avec son sujet | Le texte cité l. 1770 porte « éternelles » (les rencontres). Citation modifiée entre guillemets. |
| 2092 | cohérence | moyenne | « « toute âme goûtera la mort » (Coran) » | « goûtera le breuvage de la mort » | Texte cité l. 2068. Même ligne : « ne voit plus le royaume de la mort » pour « arriver à ne plus voir » (l. 2044). |
| 442 | cohérence | moyenne | « Dieu est lumière, et il n'y a point en lui » | « et qu'il n'y a point » ou couper la citation | Texte cité l. 412 : « et qu'il n'y a point ». Même ligne : « ni le soleil ni la lune » abrège la l. 354 sans […]. |
| 166 | typographie | moyenne | « une bonne nouvelle aux pauvres; » | Espace avant ; : ! ? comme dans le reste du livre | Motif : dans les citations de Segond, 84 signes collés (53 « ; ! ? » et 31 « : ») sur 42 lignes, contre 870 signes espacés ailleurs. Le script de fabrication ne rend insécables que les espaces existantes : l'écart restera visible à l'impression. |
| 3 | typographie | moyenne | « J'ai vu, en voyageant » | Apostrophe typographique ’ | Motif : 1 833 apostrophes droites, 0 courbe. Le script ne convertit les apostrophes que pour l'édition anglaise. |
| 93 | grammaire | moyenne | « les protestants en comptent 39 livres, les catholiques 46 » | « y comptent 39 livres » ou « en comptent 39 » | Pronom « en » redondant avec « livres ». |
| 2208 | grammaire | moyenne | « là où l'on croit souvent qu'elles se rejoignent » | « que les traditions se rejoignent » | « elles » sans antécédent : c'est la première phrase sous le titre. |
| 2242 | accord | moyenne | « le christianisme et l'islam attendent […], chacune avec ses propres accents » | « chacun avec ses propres accents » | Les trois sujets sont masculins. |
| 2500 | cohérence | moyenne | « perdue par la source numérique (« cœur »), a été rétablie » | (« coeur ») | L'exemple devrait montrer la forme fautive, comme le fait la note de la l. 2507. |
| 1158 | cohérence | basse | « Et qu'est-ce, bhikkhus, que la parole juste ? » | « Bhikkhus » ou « bhikkhus » partout | Minuscule l. 1158 et 1582, majuscule l. 154 et 284 (5 fois), dans des traductions de travail d'après le même traducteur. |
| 562 | cohérence | basse | « dont « le reste est le commentaire » » | Citer exactement ou ôter les guillemets | Motif : autres fragments entre guillemets qui s'écartent du texte cité — l. 562 (« en est »), 662 (« Soyez donc », « sa pitié »), 882 (« leurs offenses » omis), 1096, 1406 (« seulement » omis), 1750, 2194 (« de son saint nom »). |
| 17 | typographie | basse | « Non pas en résumant ce que « toutes les religions disent » » | Rien à faire si le livre passe toujours par le script | Motif : aucune espace insécable dans la source (870 espaces ordinaires avant ; : ! ? et 556 autour des guillemets). Le script les convertit pour l'édition KDP ; tout autre export produira des signes orphelins en début de ligne. |
| 1088 | typographie | basse | `"Ô Envoyé de Dieu, qui a le plus droit…"` | Guillemets de second rang “ ” | 8 guillemets droits à l'intérieur d'une citation entre « », seule occurrence du livre. |
| 116 | typographie | basse | « l'auteur du Mahâbhârata » | Fixer une règle pour les titres d'œuvres | Motif : italique irrégulier. Mahâbhârata en italique sur 2 lignes sur 15, Rig-Veda 3 sur 7, Lois de Manou 2 sur 12 ; Râmâyana (l. 53 / 122), Hitopadésa (466 / 566), Sefer HaBrit (498 / 566, 2408), Fâtiha (104 / 2455), Nuage (2146 / 2194), Nirvâna (2244 seulement). |
| 270 | cohérence | basse | « trad. Zadoc Kahn, Bible du Rabbinat, 1899-1906 » | Même forme partout | Motif : Zadoc Kahn sans date 47 fois, avec date 1 fois, alors que Segond, Kazimirski, Burnouf et Hû sont toujours datés. « (extrait) » figure 10 fois, mais bien d'autres citations coupées par […] ne le portent pas. Hershon avec titre l. 490, sans titre ailleurs. |
| 1042 | cohérence | basse | « Talmud de Babylone, Qiddouchin 31a » | Harmoniser la translittération de l'hébreu | Graphie française (Qiddouchin, Soukka, Érouvin, cacherout) mêlée à la graphie internationale (Shabbat, Shammaï, Shema, Pirkei Avot). |
| 686 | cohérence | basse | « Les Yoga-sûtra en décrivent le fruit » | Fixer la règle du pluriel | « Veda » et « Yoga-sûtra » invariables, mais « Upanishads » (12 fois), « Purânas », « rishis », « sûtras », « Tathâgatas ». |
| 156 | cohérence | basse | « Sermon de Bénarès (Dhammacakkappavattana Sutta) 2-3 » | « sermon de Bénarès » ou majuscule partout | Minuscule l. 216 et 2489. |
| 1526 | cohérence | basse | « des prières adressées aux bouddhas » | « Bouddhas » ou minuscule partout | « les Bouddhas » l. 2282. |
| 5 | cohérence | basse | « vouloir L'enfermer dans nos frontières, c'est réduire sa grandeur » | « Sa grandeur », ou « l'enfermer » | Majuscule de révérence appliquée à un pronom sur deux. Même flottement l. 354 (« Quand Il brille, tout brille après lui »). |
| 578 | ponctuation | basse | « à la peine, patient ; Joyeux, toujours en état d'Union » | Minuscule, ou retour à la ligne entre les versets | Citation : vérifier. Majuscule après point-virgule à la jonction de deux versets ; même cas l. 1326 (« violent ; De cet appétit ») et l. 1190 (« mensonge ; Ne cachez »). |
| 924 | ponctuation | basse | « qui fait droit à l'orphelin et à la veuve » | Ouvrir par « […] » | Citation tronquée commençant par une minuscule sans marque de coupe ; même cas l. 2016 et 1830. Ailleurs la coupe est signalée (l. 644, 864, 1632). |
| 736 | ponctuation | basse | « qui vous maltraitent et qui vous persécutent, […] » | Supprimer la virgule avant […] | La citation se termine sur une virgule, sans ponctuation finale. |
| 934 | ponctuation | basse | « la bienfaisance est supérieure à l'aumône : — l'aumône n'est que » | Supprimer le tiret | Traduction de travail. Deux-points suivis d'un tiret ; même cas l. 1054 (« […] : — Soutenu par eux »). |
| 844 | ponctuation | basse | « à celui que l'on accorde : c'est la seule demande […] aussitôt : » | Remplacer le premier deux-points par un point ou un point-virgule | Deux deux-points dans la même phrase ; même cas l. 1270 et l. 566. |
| 496 | grammaire | basse | « Écrit apocryphe, reçu dans aucun canon. » | « qui n'est reçu dans aucun canon » | Négation sans « ne » ; repris l. 2481. |
| 2476 | orthographe | basse | « dirigée par le grand-rabbin Zadoc Kahn » | « grand rabbin » | Sans trait d'union. |
| 2232 | cohérence | basse | « ## Révélation ou éveil » | « Révélation ou Éveil » | « l'Éveil » du Bouddha porte la majuscule 11 fois ailleurs. |
| 970 | ponctuation | basse | « qui, pour l'amour de Dieu donne de son avoir » | Virgule après « Dieu » | Citation (Coran 2, 177) : vérifier contre la source. Incise non refermée. |
| 1608 | ponctuation | basse | « Louange à Dieu, maître de l'univers » | Virgule en fin de verset | Citation (Coran 1, 2) : vérifier. Seul verset de la sourate sans ponctuation finale. |
| 326 | typographie | basse | « le Vivant, l'immuable » | « l'Immuable » | Citation (Coran 2, 255) : vérifier. Un seul des deux noms divins porte la majuscule. |
| 1242 | cohérence | basse | « une épha exacte, un men exact » | Vérifier le mot « men » | Citation (Lévitique 19, 36) : vérifier contre la source. La note l. 1244 glose « le men (hîn) » ; terme inhabituel. |
| 214 | structure | basse | `#### Ce qui converge` (sous `### Islam`) | Sans objet si la table des matières s'arrête au niveau 2 | Motif : les 19 synthèses (titres de niveau 4) suivent le titre de niveau 3 « Islam » et en dépendent hiérarchiquement. Une table automatique plus profonde les rangerait sous Islam. |
| 1 | structure | basse | `# Pourquoi ce livre` | Sans objet si le script fournit titre et sommaire | Le fichier n'a ni titre de livre ni table des matières : rien à confronter aux titres réels. Titres répétés à l'identique (« Hindouisme », « Judaïsme »… 20 fois chacun), d'où des ancres identiques en EPUB. Aucun niveau sauté. |
| 490 | structure | basse | `d'après Hershon, *A Talmudic Miscellany*, 1880` | Écrire `<em>…</em>` comme l. 150, 228 et 2364 | Motif : 19 lignes `<p class="ref">` emploient l'italique Markdown dans du HTML brut (490, 502, 506, 528, 1244, 1544, 1630, 1696, 2110, 2114, 2136, 2142, 2150, 2156, 2162, 2168, 2176, 2182, 2188). Le script le rattrape par une substitution ; tout autre convertisseur affichera les astérisques. |
| 2348 | cohérence | basse | « Les formulations de la Règle d'or citées au chapitre 3 » | « Les principales formulations… » | Le tableau omet l'Hitopadésa, Luc 6, 31, le Sefer HaBrit et la variante de Muslim, tous cités au chapitre 3. |
| 2408 | cohérence | basse | « Les dates que donne ce livre, des hymnes du Rig-Veda » | « Les principales dates… » | La chronologie omet des dates données dans le texte : Hitopadésa (XIIᵉ s., l. 466), Shankara (l. 122), Nicée et Constantinople (l. 2212), an-Nawawî (l. 106). |
