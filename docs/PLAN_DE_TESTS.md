# Plan de tests — IntegraNum

Ce document recense les cas de test unitaires, de sécurité, de validation, d'intégration et de vérification réelle de l'interface. La suite complète comporte actuellement 188 tests. Les sections antérieures consignent les validations historiques; la section 13 consigne les derniers contrôles d'affichage mathématique et prévaut sur les états plus anciens.

## 1. Tests de sécurité et d'analyse AST (`tests/unit/test_fonctions.py`)

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande / Procédure | Résultat observé | Statut |
|---|---|---|---|---|---|---|
| SEC-01 | Expression vide | `""`, `"   "`, `"\n\t"` | `ErreurExpression` avec message guidant l'utilisateur | `.venv/bin/python -m pytest tests/unit/test_fonctions.py` | 3 cas rejetés avec `ErreurExpression` | PASS |
| SEC-02 | Syntaxe invalide | `"2x"`, `"x**"`, `"sin("`, `"x + * 2"`, `"1 + )"` | `ErreurExpression` explicite; `2x` recommande `2*x` | `.venv/bin/python -m pytest tests/unit/test_fonctions.py` | 5 cas rejetés; message `2*x, pas 2x` vérifié | PASS |
| SEC-03 | Appels et fonctions interdites | `"eval('x')"`, `"exec('x=1')"`, `"__import__('os').system('ls')"`, `"open('/etc/passwd')"`, `"pow(x, 2)"`, `"globals()"` | Rejet avant évaluation (`ErreurExpression`) | `.venv/bin/python -m pytest tests/unit/test_fonctions.py` | 9 cas rejetés avec `ErreurExpression` | PASS |
| SEC-04 | Constructions Python interdites | `"x.__class__"`, `"[x for x in [1,2]]"`, `"(lambda t: t)(x)"`, `"x[0]"`, `"y := 1"`, `"True"`, `"1j"`, `"y + 1"` | Rejet par liste blanche AST (`ErreurExpression`) | `.venv/bin/python -m pytest tests/unit/test_fonctions.py` | 16 cas rejetés avec `ErreurExpression` | PASS |
| SEC-05 | Longueur et profondeur excessives | Expression > 200 car., `"sin("*26 + "x" + ")"*26` | `ErreurExpression` | `.venv/bin/python -m pytest tests/unit/test_fonctions.py` | 2 cas rejetés avec `ErreurExpression` | PASS |
| SEC-06 | Domaine et erreurs numériques | `"1/x"` en `0`, `"sqrt(x)"` en `-0.1`, `"log(x)"` en `0`/`-2`, `"x**1000"`, `"x**(-2)"` en `0`, `"x**0.5"` en `-2`, `"exp(1000)"`, `"tan(pi/2)"` | `ErreurDomaineMathematique` explicite | `.venv/bin/python -m pytest tests/unit/test_fonctions.py` | 8 tests passés avec `ErreurDomaineMathematique` | PASS |

## 2. Tests de validation des paramètres (`tests/unit/test_validation.py`)

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande / Procédure | Résultat observé | Statut |
|---|---|---|---|---|---|---|
| VAL-01 | Bornes `a >= b` | `(1, 1)`, `(2, 0)`, `(5, -5)` | `ErreurValidation` : `a < b` requis | `.venv/bin/python -m pytest tests/unit/test_validation.py` | 3 cas rejetés avec message explicite | PASS |
| VAL-02 | Bornes non numériques / non finies | `"abc"`, `None`, `True`, `inf`, `-inf`, `nan` | `ErreurValidation` | `.venv/bin/python -m pytest tests/unit/test_validation.py` | 8 cas rejetés avec `ErreurValidation` | PASS |
| VAL-03 | Subdivisions `n` invalides | `0`, `-1`, `-10`, `2.5`, `4.0`, `"abc"`, `"4.5"`, `None`, `True`, `100001` | `ErreurValidation` | `.venv/bin/python -m pytest tests/unit/test_validation.py` | 10 cas rejetés avec `ErreurValidation` | PASS |
| VAL-04 | Simpson avec `n` impair | `n = 5`, méthode `"simpson"` | `ErreurValidation` sans modification silencieuse de `n` | `.venv/bin/python -m pytest tests/unit/test_validation.py` | Rejeté avec message dédié ; autres méthodes acceptent `n` impair | PASS |
| VAL-05 | Aucune méthode sélectionnée / inconnue | `[]`, `None`, `["monte_carlo"]` | `ErreurValidation` | `.venv/bin/python -m pytest tests/unit/test_validation.py` | Rejetés avec `ErreurValidation` | PASS |

## 3. Tests mathématiques des méthodes (`tests/unit/test_methodes.py`)

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande / Procédure | Résultat observé | Statut |
|---|---|---|---|---|---|---|
| MAT-01 | Fonction constante `1` | `f(x)=1`, `[0, 2]`, `n=10` | `2.0` pour les 5 méthodes (`tol=1e-12`) | `.venv/bin/python -m pytest tests/unit/test_methodes.py` | 5 méthodes conformes à `2.0` | PASS |
| MAT-02 | Identité `x` | `f(x)=x`, `[0, 1]`, `n=10` | `0.5` (milieu/trapèzes/Simpson), `0.45` (gauche), `0.55` (droite) | `.venv/bin/python -m pytest tests/unit/test_methodes.py` | Conforme (`tol=1e-12`) | PASS |
| MAT-03 | Fonction affine `2*x + 1` | `f(x)=2*x+1`, `[0, 2]` | `6.0` (milieu/trapèzes/Simpson à `n=8`), `5.6`/`6.4` (G/D à `n=10`) | `.venv/bin/python -m pytest tests/unit/test_methodes.py` | Conforme (`tol=1e-12`) | PASS |
| MAT-04 | Quadratique `x**2` | `f(x)=x**2`, `[0, 1]` | `1/3` exact à `n=2` pour Simpson (`tol=1e-14`), trapèzes/milieu `1e-4` (`n=100`), G/D `1e-3` (`n=1000`) | `.venv/bin/python -m pytest tests/unit/test_methodes.py` | Conforme aux tolérances par ordre | PASS |
| MAT-05 | Trigonométrique `sin(x)` | `f(x)=sin(x)`, `[0, pi]` | `2.0` selon l'ordre de chaque méthode | `.venv/bin/python -m pytest tests/unit/test_methodes.py` | Conforme (`tol` adaptées) | PASS |
| MAT-06 | Aire algébrique | `f(x)=x**3 - x` sur `[-1, 1]` et `[0, 1]` | `0.0` sur `[-1, 1]`, `-0.25` sur `[0, 1]` | `.venv/bin/python -m pytest tests/unit/test_methodes.py` | Conforme (`tol=1e-12`) | PASS |
| MAT-07 | Grand `n = 100 000` | `sin(x)` sur `[0, pi]`, `n=100000` | Calcul fiable sans dépassement et aperçu limité à 50 points | `.venv/bin/python -m pytest tests/unit/test_methodes.py` | 5 méthodes exécutées, `apercu_tronque=True`, 50 pts affichés | PASS |

## 4. Tests de référence SciPy, erreurs et convergence (`test_reference.py`, `test_erreurs.py`)

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande / Procédure | Résultat observé | Statut |
|---|---|---|---|---|---|---|
| REF-01 | Référence SciPy `quad` | `1`, `x**2`, `sin(x)`, `1/(1+x**2)`, `x**3-x` | Valeurs de référence conformes (`tol=1e-10`) | `.venv/bin/python -m pytest tests/unit/test_reference.py` | 5 cas conformes | PASS |
| REF-02 | Échec contrôlé sur singularité | `1/x` sur `[-1, 1]` | `ErreurReference` explicite | `.venv/bin/python -m pytest tests/unit/test_reference.py` | `ErreurReference` levée proprement | PASS |
| ERR-01 | Erreurs absolue et relative | `ref=2.0, approx=1.9` | `E_abs=0.1`, `E_rel=0.05` | `.venv/bin/python -m pytest tests/unit/test_erreurs.py` | Conforme (`tol=1e-12`) | PASS |
| ERR-02 | Référence nulle ou quasi nulle | `ref=0.0`, `ref=1e-16` | `E_rel=None` et affichage `"Non définie"` | `.venv/bin/python -m pytest tests/unit/test_erreurs.py` | `"Non définie"` retourné sans division par zéro | PASS |
| ERR-03 | Étude de convergence | `sin(x)` sur `[0, pi]`, `n=2..128` | Décroissance de l'erreur avec `n` | `.venv/bin/python -m pytest tests/unit/test_erreurs.py` | Erreur décroissante et Simpson < Trapèzes | PASS |

## 5. Tests graphiques, intégration et interface Streamlit

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande / Procédure | Résultat observé | Statut |
|---|---|---|---|---|---|---|
| GFX-01 | Tracés fonction, approximations, convergence | `x**3-x`, `sin(x)-0.3`, `1`, `x**2`, `n=100000` | Figures PNG valides, plafonnement visuel à 120 subdivisions, log sans crash sur `E=0` | `.venv/bin/python -m pytest tests/unit/test_graphiques.py` | 6 tests passés, en-têtes PNG valides | PASS |
| HIS-01 | Historique SQLite local | Enregistrement, lecture, suppression | Persistance et nettoyage opérationnels | `.venv/bin/python -m pytest tests/unit/test_historique.py` | Passé (`tmp_path`) | PASS |
| HIS-02 | Erreurs d'accès SQLite | Chemin de base de données pointant vers un répertoire | Lecture et écriture remontent `sqlite3.OperationalError` pour traitement par l'interface | `.venv/bin/python -m pytest tests/unit/test_historique.py` | 2 opérations en erreur contrôlée vérifiées | PASS |
| EXP-01 | Export des résultats CSV | Résultats calculés de `x**2` sur `[0,1]` avec Simpson, `n=2` | BOM UTF-8, en-tête, référence et approximation présentes | `.venv/bin/python -m pytest tests/unit/test_exports.py` | Vérifié sur les données calculées, contenu et encodage conformes | PASS |
| INT-01 | Parcours complet + reprise après erreur | `sin(x)` complet (`n=16`), `x**3-x`, puis entrées invalides | Résultats complets et maintien de la disponibilité après erreur | `.venv/bin/python -m pytest tests/integration/test_calcul_complet.py` | 3 tests d'intégration passés | PASS |
| UI-01 | Tests d'interface Streamlit (`AppTest`) | Chargement initial, navigation, formule live, exemples, référence nulle, Simpson `n=5`, invalides, modification, grand `n`, historique | Trois vues, aucun crash, résultats et erreurs cohérents | `python -m pytest -q tests/integration/test_app_streamlit.py` | 17 scénarios passent après le lot 2. | PASS |
| UI-02 | Démarrage HTTP et parcours visuel navigateur | Streamlit port 8520; Chrome/Playwright; calcul `x**2`, puis recalcul `sin(x)` | Trois onglets utilisables, états cohérents, graphiques actualisés et chargement historique possible | `/tmp/integranum-browser-py312/bin/python /tmp/integranum_interface_minimal.py` | Santé HTTP observée; calcul/recalcul, étapes, comparatif, courbe, approximation et restauration historique parcourus. Captures `integranum-minimal-*.png`. | PASS |
| UI-03 | Responsive des trois onglets | Viewports 900 et 390 px | Aucun débordement horizontal; formulaire et onglets accessibles | Playwright, mesure `document.documentElement.scrollWidth` | 900 px -> 900 px; 390 px -> 390 px; formulaire empilé et trois onglets visibles. | PASS |
| UI-04 | Courbe et détails intermédiaires | `x**2` sur `[0,1]`, puis `sin(x)` sur `[0,π]` | Courbes, approximations, points, pas et substitutions suivent le calcul courant | Chrome/Playwright et `tests/integration/test_calcul_detaille.py` | Courbe sinusoïdale et rectangles n=20 vus après recalcul; points et substitutions conformes aux données moteur. | PASS |
| EXP-02 | Téléchargements navigateur CSV/PNG | Calcul réel `x**2`, puis clics sur les 2 boutons | Fichiers récupérés, contenu CSV et signature/dimensions PNG valides | Playwright `expect_download`, lecture CSV, contrôle en-tête IHDR | CSV 580 octets/13 lignes avec référence et Simpson; PNG 57 805 octets, 1183 × 630. | PASS |
| ENV-01 | Installation propre suivant README | Venv temporaire Python 3.12.16 puis `pip install -r requirements.txt` | Installation isolée, tests et lancement possibles sans `.venv` | Commandes réelles notées dans `JOURNAL_VALIDATION.md` | Installation réussie; application servie et utilisée en navigateur; 129 tests passés à cette phase. `.venv` préservé. La suite mise à jour passe à 144 tests. | PASS |
| ENV-02 | Compatibilité et compilation | Python 3.12.16 temporaire et Python 3.14.4 du projet | Suite et compilation sans échec | `python -m pytest -q`; `python -m compileall -q app.py src tests` | Vérification initiale à 129 tests; revalidation après ajout du parcours : 144 tests réussis sur chacune des versions, compilation réussie sur chacune. Python 3.11 absent, non vérifié. | PASS |

## 6. Parcours pédagogique et reprise d'historique (phase du 9 décembre 2026)

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande / Procédure | Résultat réellement observé | Statut |
|---|---|---|---|---|---|---|
| PRES-01 | Conversion de l'expression pour présentation mathématique | `x**2`, `sin(x)`, `2*x+1`, expressions non prises en charge | Formule LaTeX fidèle ou repli textuel; validation AST existante; aucun calcul symbolique revendiqué | `.venv/bin/python -m pytest -q tests/unit/test_presentation.py` | 6 tests passent; rendu x² et 2x+1 observé dans Chrome | PASS |
| MAT-DTL-01 | Cohérence des points et étapes calculées | `x**2` [0,1], `sin(x)` [0,π], `2*x+1` [0,2], `1` [0,2] | Tableau d'aperçu cohérent avec les tableaux du moteur et les cinq méthodes | `.venv/bin/python -m pytest -q tests/integration/test_calcul_detaille.py tests/unit/test_methodes.py` | 4 parcours mathématiques passent; indices/abscisses/valeurs et limites d'aperçu vérifiés | PASS |
| UI-05 | Édition, recalcul et invalidation | Édition d'expression/paramètres, calcul affine, puis expression hors domaine | Mise à jour après succès; après échec, résultats antérieurs cachés jusqu'au prochain succès | `tests/integration/test_app_streamlit.py` et parcours Playwright | AppTest passe; Chrome a montré le calcul sin(x) actualisé et un écran sans résultat obsolète après erreur | PASS |
| HIS-03 | Sélection d'un calcul antérieur | Deux résultats enregistrés, choix de l'entrée la plus ancienne | Paramètres et méthodes restaurés; étapes et résultats reconstruits; aucune ligne SQLite supplémentaire | `tests/integration/test_app_streamlit.py` et sélection Chrome | AppTest passe; Chrome a chargé une entrée historique et restauré sa fonction et ses bornes | PASS |
| UI-06 | Rendu des trois onglets et responsive | Calcul / Étapes / Résultats; largeurs 1440, 900 et 390 px | Exactement trois onglets principaux, sections lisibles, absence de débordement horizontal | Playwright/Chrome, captures `docs/validation-captures/integranum-minimal-*.png` | Trois onglets observés; scrollWidth égal au viewport à 900 et 390 px; formulaire empilé et historique repliable inspectés | PASS |
| GFX-02 | Graphiques actualisés après recalcul | Premier `x**2` [0,1], puis `sin(x)` [0,π], n=20 | Courbe et rectangles correspondent à l'expression et aux bornes du résultat courant | Chrome/Playwright, capture `integranum-minimal-resultats-sin.png` | Courbe et approximation sin(x) observées après recalcul; le rendu PNG est le même fichier que l'export. | PASS |
| REG-01 | Suite complète après simplification de l'interface | Dépôt complet, Python 3.14.4 et 3.12.16 | Suite sans échec par version | `.venv/bin/python -m pytest -q`; `/tmp/integranum-validation-py312/bin/python -m pytest -q` | Résultat final consigné dans la dernière entrée du journal de validation. | PASS |

## 7. Présentation mathématique académique — 9 décembre 2026

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande / Procédure | Résultat réellement observé | Statut |
|---|---|---|---|---|---|---|
| PRES-02 | Substitutions mathématiques visibles | `x**2`, `[0,1]`, `n=10`, cinq méthodes | Formules, termes numériques et résultats moteur visibles sans expandeur | AppTest `test_navigation_et_vue_detaillee_affichent_les_donnees_moteur`; Playwright Chrome | Détails DOM : gauche `0,1 × [0 + 0,01 + … + 0,81]`, trapèzes somme intérieure `2,85` et Simpson sommes impairs/pairs `1,65` / `1,2`; valeurs moteur respectives `0,285`, `0,335`, `0,33333333`. | PASS |
| PRES-03 | Méthodes cochées uniquement | Gauche, milieu et trapèzes sélectionnés | Les étapes et le tableau omettent droite et Simpson | AppTest `test_etapes_ne_presentent_que_les_methodes_selectionnees` | Seules les trois méthodes choisies sont rendues; assertions réussies. | PASS |
| UI-07 | Interface et responsive après épuration | Chrome, calcul `x**2`, viewports 900 et 390 px | Trois onglets, une approximation principale, aucun débordement de document | `/tmp/integranum-browser-py312/bin/python /tmp/integranum_academique_visual.py` | Chrome a rendu les formules KaTeX, le tableau et le graphique; `scrollWidth` égale 900 et 390; captures `integranum-academique-*.png`. | PASS |

## 8. Lot 1 — saisie et interprétation des expressions — 9 décembre 2026

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande / Procédure | Résultat réellement observé | Statut |
|---|---|---|---|---|---|---|
| AST-07 | Notations de puissance et logarithme | `x^2`, `ln(x)`, expressions composées | Normalisation vers AST `**` et `log`, même liste blanche | `python -m pytest -q tests/unit/test_fonctions.py tests/unit/test_presentation.py` | `x^2` et `ln(x)` évalués/rendus; appels interdits restent rejetés; **73 passed**. | PASS |
| UI-08 | Aperçu vivant et exemples rapides | Formule par défaut; choix de l'exemple sinus; saisie `2x` | Formules `f(x)`/intégrale actualisées; exemple remplit tous les champs; `2x` explique `2*x` | `python -m pytest -q tests/integration/test_app_streamlit.py` | AppTest vérifie aperçu, bornes, `n`, description et erreur sous le champ; **16 scénarios passent**. | PASS |
| REG-02 | Suite complète après lot 1 | Dépôt complet, Python 3.14.4 | Aucun échec | `python -m pytest -q` (environnement `.venv`) | **156 passed, 0 failed** en 35.01 s. | PASS |

## 9. Lot 2 — navigation et calcul pas à pas — 9 décembre 2026

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande / Procédure | Résultat réellement observé | Statut |
|---|---|---|---|---|---|---|
| UI-09 | Navigation par état et redirection | Calcul valide puis Simpson avec `n=5` | Après succès, ouvrir l'étape 2; après échec, revenir à l'étape 1 | AppTest `test_calcul_valide_et_formulaire_epure`, `test_erreur_simpson_n_impair_puis_reprise` | Les valeurs `onglet_actif` observées sont respectivement Étape 2 et Étape 1. | PASS |
| UI-10 | État vide et navigation de reprise | Onglet 2 sans résultat puis calcul échoué | Message prescrit et bouton d'accès à l'équation dans les deux cas | AppTest `test_onglet_vide_avant_calcul_et_bouton_de_navigation`; scénario Simpson impair | Le texte et le bouton apparaissent avant calcul et après échec; le bouton ouvre l'étape 1. | PASS |
| UI-11 | Barre récapitulative et bouton de modification | Résultat valide | Afficher `f(x), a, b, n`, méthodes et accès à la saisie | AppTest `test_recalcul_depuis_details_actualise_equation_bornes_et_resultats` | Le bouton ouvre la vue d'équation et un recalcul actualise les étapes. | PASS |
| UI-12 | Courbes dans l'étape 7 | `x**2` sur `[0,1]` | Courbe fonction/aire puis approximation de méthode | AppTest `test_navigation_et_vue_detaillee_affichent_les_donnees_moteur` | Le sous-titre étape 7 est présent et deux éléments image sont rendus. | PASS |
| REG-03 | Suite complète après lot 2 | Dépôt complet, Python 3.14.4 | Aucun échec | `python -m pytest -q` (environnement `.venv`) | **157 passed, 0 failed** en 41.73 s. | PASS |

## 10. Lots 3 et 4 — format numérique et documentation — 10 décembre 2026

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande / Procédure | Résultat réellement observé | Statut |
|---|---|---|---|---|---|---|
| NUM-01 | Format cohérent des nombres du tableau | Valeurs approchées, erreurs absolues/relatives et pourcentages | Huit chiffres significatifs au plus, virgule décimale, format uniforme | `python -m pytest -q tests/integration/test_app_streamlit.py` | AppTest vérifie notamment `5,5` et l'absence de point décimal dans la colonne des approximations. | PASS |
| GFX-03 | Format des axes du graphique | Fonction sur `[0,1]` | Graduations décimales avec virgule | `python -m pytest -q tests/unit/test_graphiques.py` | Le formateur de graduation rend `0,25`; les tests graphiques passent. | PASS |
| LOT3-01 | Tests ciblés de présentation numérique et exports | Interface, graphiques, CSV | Pas de régression de rendu ni d'export | `python -m pytest -q tests/integration/test_app_streamlit.py tests/unit/test_graphiques.py tests/unit/test_exports.py` | **24 passed, 0 failed en 47.89 s** sous Python 3.14.4. | PASS |
| REG-04 | Suite complète après lots 3 et 4 | Dépôt complet, Python 3.14.4 | Aucun échec | `source .venv/bin/activate && python -m pytest -q` | **157 passed, 0 failed en 35.24 s** sous Python 3.14.4. | PASS |
| DOC-01 | Cohérence des documents de référence et utilisateur | Noms des vues, syntaxe `^`/`ln`, commandes utilisateur | Documents conformes à l'interface et à l'analyse sécurisée | Contrôle Python des sections, termes de navigation, politique de sécurité, numérotation README et compte de captures | Navigation décrite comme trois vues horizontales; puissance `^` et alias `ln` documentés; numérotation README séquentielle; 114 PNG comptés, aucun effacé. | PASS |

## 11. Simplification et recentrage — 10 décembre 2026

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande ou procédure | Résultat réellement observé | Statut |
|---|---|---|---|---|---|---|
| UI-13 | Deux vues et saisie épurée | Chargement initial et calcul valide | Deux choix horizontaux exacts; aucune section d'historique, aucun aperçu mathématique dans la saisie; champs numériques compacts | `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py tests/integration/test_calcul_detaille.py tests/unit/test_graphiques.py` | AppTest confirme les deux choix, l'absence de LaTeX avant calcul, les trois champs numériques, un seul graphique après calcul et l'absence d'interface d'historique; largeur relative de l'expression réduite dans `app.py`. | PASS |
| GFX-04 | Graphique intégré et aire algébrique | `sin(x)-0.3` sur `[0,π]`, cinq méthodes | Une figure/axe par méthode, bornes exactes, zones positive et négative de `f(x)` visibles avec la construction sélectionnée | `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py tests/integration/test_calcul_detaille.py tests/unit/test_graphiques.py` | Les cinq figures PNG sont produites; les zones signées, les limites `[0,π]` et l'axe unique sont vérifiés. | PASS |
| MAT-DTL-02 | Cohérence étapes et résultats | `x**2` sur `[0,1]`, `sin(x)` sur `[0,π]`, `2*x+1` sur `[0,2]` | Points et substitutions issus du moteur; tableau et erreurs cohérents avec SciPy; les cinq méthodes fonctionnent | `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py tests/integration/test_calcul_detaille.py tests/unit/test_graphiques.py` | 28 tests ciblés passent; Simpson impair, référence nulle, formules et parcours de calcul sont couverts. | PASS |
| UI-14 | Contrôle visuel responsive | Bureau et viewport mobile ~390 px | Deux vues lisibles, champs sans débordement | Navigateur Playwright/Selenium | Aucun navigateur d'automatisation disponible (`playwright=False`, `selenium=False`); contrôle visuel non exécuté dans cette session. | BLOQUÉ |
| REG-05 | Suite complète après les changements | Dépôt complet, Python 3.14.4 | Aucun échec | `.venv/bin/python -m pytest -q` | **158 passed, 0 failed en 22.78 s** sous Python 3.14.4. | PASS |

## 12. Calcul guidé et comparaison facultative — 10 décembre 2026

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande ou procédure | Résultat réellement observé | Statut |
|---|---|---|---|---|---|---|
| UI-15 | Deux vues, navigation et absence d'historique | Chargement, calcul valide, puis invalidation | Deux vues exactes; succès vers la vue 2, état vide navigable, aucune écriture SQLite | `source .venv/bin/activate && python -m pytest -q tests/integration/test_app_streamlit.py` | 27 tests AppTest passent; navigation et absence de création SQLite confirmées. | PASS |
| UI-16 | Formulaire réactif et exemples | `x**2`, bornes, `n`, exemple sinus, `x^2`, `ln(x)`, `2x` | Aperçu actualisé; pas de formulaire; incréments de 1; méthode Simpson par défaut; aide et messages français | AppTest `test_apercu_latex_reagit_aux_bornes_et_subdivisions`, `test_exemple_rapide_remplit_expression_bornes_et_n`, `test_simpson_impair_avertit_des_la_saisie` | Changements d'expression/bornes/n, exemple et avertissement Simpson vérifiés; toutes les assertions AppTest passent. | PASS |
| UI-17 | Une méthode dans les étapes et deux graphiques | Chacune des cinq méthodes sur `x**2` `[0,1]`; `sin(x)` `[0,π]` | Une seule méthode dans les étapes; points moteur et courbe/approximation visibles | AppTest `test_etapes_ne_presentent_que_la_methode_choisie`, `test_navigation_et_vue_detaillee_affichent_les_donnees_moteur`, `test_sinus_sur_zero_pi_jusqu_au_resultat` | Les cinq choix sont testés individuellement; deux graphiques apparaissent; référence sinus conforme à 2. | PASS |
| ERR-04 | Erreurs substituées et référence nulle | `x**2` `[0,1]`; `x**3-x` `[-1,1]` | `E_abs`/`E_rel` affichées avec valeurs; erreur relative non définie sans division par zéro | AppTest `test_calcul_valide_et_formulaire_epure`, `test_saisie_reference_nulle` | Substitutions vérifiées sur les valeurs calculées; référence nulle rend « Non définie ». | PASS |
| OPT-01 | Comparaison facultative | Case désactivée puis activée | Rien de comparatif par défaut; tableau, convergence, exports CSV/PNG dans un expandeur à la demande | AppTest `test_comparaison_facultative_absente_puis_completee_sur_demande` | L'état par défaut n'affiche pas l'expandeur; l'activation exécute les cinq méthodes et rend l'expandeur/export. | PASS |
| DOC-02 | Documents à jour | `AGENTS.md` §9, cahier des charges, README, guide | Deux vues; F10 Facultative; historique UI absent; commandes et parcours concordants | Relecture des sections modifiées et recherche des anciens libellés | Références principales actualisées; exemples README numérotés de 1 à 5 sans doublon. | PASS |
| VIS-02 | Contrôle navigateur responsive | Bureau et largeur mobile ~390 px | Contrôle réel visuel des deux vues | Vérifier les dépendances navigateur puis ouvrir l'application | Playwright, Selenium et Pyppeteer indisponibles; aucun contrôle visuel actuel à 390 px n'a pu être réalisé. | BLOQUÉ |
| REG-06 | Suite complète après le lot documentaire | Dépôt complet, Python 3.14.4 | Tous les tests passent | `source .venv/bin/activate && python -m pytest -q` | **167 passed, 0 failed en 39.67 s** sous Python 3.14.4. | PASS |

## 13. Puissances lisibles et rendu mathématique — 10 décembre 2026

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande ou procédure | Résultat réellement observé | Statut |
|---|---|---|---|---|---|---|
| AST-08 | Puissances Unicode et sécurité AST | `x^2`, `x⁰` à `x⁹`, `x¹⁰`, `(x+1)³`, `x.__class__²`, `__import__('os')²` | Puissances converties avant l'analyse; résultats équivalents; appels/attributs interdits toujours rejetés | `source .venv/bin/activate && python -m pytest -q tests/unit/test_fonctions.py tests/unit/test_presentation.py` | Chaque chiffre exposant de `⁰` à `⁹`, la suite `¹⁰` et les nœuds interdits sont testés; la liste blanche reste inchangée. | PASS |
| UI-18 | Exemple initial, aperçu et récapitulatif LaTeX | Champ initial `x^2`, puis `x^2`, `x²` et `x**2` | Champ initial lisible; aperçu et récapitulatif rendus via LaTeX; résultat identique et aucune expression brute dans le contenu Markdown | `source .venv/bin/activate && python -m pytest -q tests/integration/test_app_streamlit.py` | Les trois saisies donnent `1/3`; `f(x)=x^{2}` apparaît en LaTeX; le champ initial vaut `x^2`. | PASS |
| GFX-05 | Légendes/titres et repli mathtext | `x**2`; courbe et cinq figures de méthodes; moteur mathtext volontairement refusé dans le test de repli | LaTeX mathtext avec exposants; notation texte lisible sans `**` si échec; export PNG sans crash | `source .venv/bin/activate && python -m pytest -q tests/unit/test_graphiques.py` | 8 tests réussis; les figures des cinq méthodes rendent leurs légendes mathtext en PNG et le repli texte est vérifié. | PASS |
| EXP-03 | Expression dans l'export CSV | Fonction interne `x**2` | Fonction exportée en notation lisible `x^2` | `source .venv/bin/activate && python -m pytest -q tests/unit/test_exports.py` | BOM UTF-8 et ligne `Fonction;x^2` vérifiés; `x**2` absent du CSV. | PASS |
| REG-07 | Suite complète après changements d'affichage | Dépôt complet, Python 3.14.4 | Aucun échec | `source .venv/bin/activate && python -m pytest -q` | **188 passed, 0 failed en 74.45 s**. | PASS |

## 14. Conformité de l'interface au cahier des charges (§7.4, §7.6) — 11 décembre 2026

| ID | Fonctionnalité | Données d'entrée | Résultat attendu | Commande | Résultat observé | Statut |
|---|---|---|---|---|---|---|
| UI-19 | En-tête et titre de la vue 1 | Chargement initial | Titre « IntegraNum », sous-titre « Calcul et visualisation d'intégrales définies », phrase d'objectif et sous-titre « Paramètres du calcul » visibles | `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py` | Les quatre éléments sont présents dans le rendu AppTest. | PASS |
| UI-20 | Indicateur de chargement | Clic sur « Calculer » avec l'exemple initial | `st.spinner("Calcul en cours…")` entoure le calcul, et seulement lors du calcul | `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py` | Spinner appelé une fois avec « Calcul en cours… », aucun appel au chargement initial. Le test échoue si le spinner est retiré (contrôle effectué). | PASS |
| UI-21 | Largeur des graphiques | Clic sur « Calculer » avec comparaison activée | Tous les `st.image` des graphiques reçoivent `width=720` (réduite par Streamlit si l'écran est plus étroit) | `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py` | Toutes les images affichées ont `width=720`; le test échoue si la largeur repasse à `"stretch"` (contrôle effectué). | PASS |
| UI-22 | Centrage des graphiques | Clic sur « Calculer » avec comparaison activée | Chaque graphique est placé dans un `st.container(horizontal_alignment="center")` | `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py` | Autant de conteneurs centrés que d'images; le test échoue si le centrage est retiré (contrôle effectué). | PASS |
| REG-10 | Suite complète après centrage des graphiques | Dépôt complet, Python 3.13.5 | Aucun échec | `.venv/bin/python -m pytest -q` | **191 passed, 0 failed en 71.90 s**. | PASS |
| REG-09 | Suite complète après réduction des graphiques | Dépôt complet, Python 3.13.5 | Aucun échec | `.venv/bin/python -m pytest -q` | **191 passed, 0 failed en 70.94 s**. | PASS |
| REG-08 | Suite complète après ajout en-tête/chargement | Dépôt complet, Python 3.13.5 | Aucun échec | `.venv/bin/python -m pytest -q` | **190 passed, 0 failed en 52.84 s**. | PASS |
