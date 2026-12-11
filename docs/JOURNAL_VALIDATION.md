# Journal de validation — IntegraNum

Ce document consigne l'historique réel des vérifications exécutées sur le projet IntegraNum.

## 1. Environnement vérifié le 9 décembre 2026

- **Système :** Linux
- **Interpréteur Python :** `Python 3.14.4` (`/usr/bin/python3` via `.venv/bin/python`)
  - **Validation complémentaire :** Python 3.12.16 dans un environnement virtuel temporaire indépendant `/tmp/integranum-validation-py312`.
  - Python 3.11 n'est pas disponible (`python3.11: command not found`) et n'a pas été testé.
- **Dépendances installées et testées :**
  - `numpy==2.5.5`
  - `scipy==1.18.1`
  - `matplotlib==3.11.2`
  - `streamlit==1.68.0`
  - `pandas==3.1.2`
  - `pytest==9.2.0`

## 2. Rectification de l'audit antérieur

Le dépôt contient déjà les modules Python, `app.py`, les tests et les guides recensés dans l'arborescence du projet. Le paragraphe antérieur décrivant un dossier initialement vide était erroné ; il ne constitue pas un constat effectué pendant cette finalisation et ne doit pas être considéré comme une preuve. Le répertoire `.git` présent est vide, donc `git status` ne peut pas s'exécuter. Les documents de référence `AGENTS.md` et `CAHIER_DES_CHARGES.md` n'ont pas été modifiés.

## 3. Journal chronologique des lots et vérifications

### Lot 0 — Audit et préparation de l'environnement
- **Mention héritée erronée, rectifiée ci-dessous :** une entrée antérieure affirmait que le dossier ne contenait que les deux documents de référence. L'audit de cette finalisation a confirmé que les sources et tests étaient déjà présents.
- **Correction documentaire :** alignement des références `docs/CAHIER_DES_CHARGES.md` dans `AGENTS.md` vers `CAHIER_DES_CHARGES.md` (à la racine), sans dupliquer le cahier des charges.
- **Commandes exécutées :**
  - `python3 -m venv .venv` -> Succès.
  - `.venv/bin/pip install --progress-bar off pytest numpy scipy matplotlib streamlit` -> Succès (code retour 0).

### Lots 1 à 5 — Développement du moteur, des graphiques, de l'interface et première exécution de tests
- **Modules créés :** `src/integranum/{fonctions,validation,methodes,reference,erreurs,graphiques,historique}.py`, `app.py`, `.streamlit/config.toml`, `pyproject.toml`, `requirements.txt`.
- **Commande exécutée :** `.venv/bin/python -m pytest`
- **Résultat observé :** `121 passed, 3 failed` en `29.26s`.
- **Erreurs détectées et corrections apportées :**
  1. `tests/unit/test_fonctions.py::test_expression_trop_profonde` : l'expression `"(" * 40 + "x" + ")" * 40` est simplifiée par `ast.parse` (les parenthèses de regroupement ne créent pas de nœuds AST imbriqués). Remplacée par `"sin(" * 26 + "x" + ")" * 26` qui génère 26 appels imbriqués et déclenche bien `PROFONDEUR_MAX_AST = 25`.
  2. `tests/integration/test_calcul_complet.py::test_parcours_complet_valide` : pour `sin(x)` sur `[0, pi]` avec `n = 16`, Simpson obtient `2.0000165910479355` (erreur `1.659e-5`, conforme à la borne théorique $O(h^4)$ : $\pi^5 / (180 \times 16^4) \approx 2.59 \times 10^{-5}$). Tolérance du test ajustée à `3e-5` (ordre réel de la méthode).
  3. `tests/integration/test_app_streamlit.py::test_expression_dangereuse_affichee_proprement` : le message retourné était `'Appel de méthode ou accès attributaire non autorisé.'` (masculin), alors que l'assertion cherchait `'non autorisée'`. Assertion corrigée sur `"non autorisé"`.

### Re-vérification après corrections (Suite complète 1)
- **Commande exécutée :** `.venv/bin/python -m pytest`
- **Résultat observé :** `124 passed in 25.17s` (0 échec).

### Lot 6 — Lancement réel de Streamlit et extension des tests d'interface
- **Démarrage réel du serveur Streamlit :**
  - Commande : `.venv/bin/streamlit run app.py --server.headless true --server.port 8501 --server.address 127.0.0.1`
  - Sortie observée : `Uvicorn server started on 127.0.0.1:8501` — démarrage sans erreur d'import ni crash.
- **Vérification navigateur Chrome (`chrome_devtools`) :**
  - Statut : **BLOQUÉ** pour raison d'environnement externe (`Could not find DevToolsActivePort for chrome at /home/ulrich/.config/google-chrome/DevToolsActivePort (ENOENT)` — le débogage distant Chrome n'est pas activé sur le poste).
- **Vérification HTTP locale depuis le sandbox :**
  - `curl` vers `127.0.0.1:8501` a reçu `400 Bad Request (Direct IP access is not allowed)` de la validation d'hôte Streamlit/Uvicorn et `403 Forbidden (Port 8501 not allowed for HTTP)` via le proxy du sandbox sur `localhost:8501`.
- **Extension des tests `AppTest` :** ajout de scénarios couvrant la sélection d'exemple à référence nulle (`x**3 - x` -> `"Non définie"`), les erreurs `a >= b`, aucune méthode sélectionnée, et le calcul grand `n = 100 000` dans `tests/integration/test_app_streamlit.py`.

### Revalidation indépendante — 9 décembre 2026
- **Commande exécutée :** `.venv/bin/python -m pytest -q`
- **Résultat observé :** `127 passed in 34.87s` (0 échec).
- **Lancement HTTP réel :** `.venv/bin/streamlit run app.py --server.headless true --server.port 8502 --server.address 127.0.0.1 --browser.gatherUsageStats false` a démarré. Une requête locale autorisée vers `/_stcore/health` a rendu `200 ok`; `/` a rendu `200` et 7 863 octets de HTML.
- **Vérification navigateur :** Chrome headless a été exécuté pendant que le serveur tournait. La capture ne montrait que les squelettes de chargement Streamlit; les composants rendus et l'interaction n'ont donc pas été confirmés visuellement. Les parcours interactifs sont testés par `AppTest` (7 scénarios, inclus dans les 127 tests).
- **Smoke tests complémentaires des options :** appel de `_generer_csv_resultats` sur les résultats réels de `x**2` a produit un CSV UTF-8 avec BOM contenant l'en-tête de référence et la ligne Simpson. Lecture et écriture SQLite avec un chemin qui est un répertoire ont toutes deux levé `sqlite3.OperationalError`, récupérable par la gestion d'erreur de l'interface.
- **Tentative réseau non élevée :** la connexion socket a été refusée par le bac à sable (`PermissionError`). Les vérifications HTTP et Chrome ont ensuite été lancées avec l'autorisation d'exécution adaptée.
- **Conclusion de validation :** moteur, intégration automatisée et démarrage HTTP vérifiés. L'inspection visuelle navigateur demeure non vérifiée; Python 3.11/3.12 n'a pas été testé. Aucune conclusion « projet terminé et validé » n'est justifiée tant que ces limites subsistent.

### Vérification finale après ajout des tests export et SQLite
- **Tests ciblés :** `.venv/bin/python -m pytest -q tests/unit/test_historique.py tests/unit/test_exports.py` -> `3 passed`.
- **Suite complète :** `.venv/bin/python -m pytest -q` -> `129 passed in 45.68s`, 0 échec.
- **Compilation :** `.venv/bin/python -m compileall -q app.py src tests` -> code retour 0, aucune erreur de syntaxe.
- **État du bilan antérieur à la phase ci-dessous :** les changements de code et tests étaient couverts; l'inspection navigateur complète et Python 3.12 restaient alors à vérifier. La phase finale ci-dessous lève ces deux points; Python 3.11 reste indisponible.

### Phase finale de validation — 9 décembre 2026

- **Installation propre, Python 3.12.16 :**
  - `python3.12 -m venv /tmp/integranum-validation-py312` -> succès; environnement du projet `.venv` conservé.
  - `/tmp/integranum-validation-py312/bin/python -m pip install --upgrade pip` -> succès.
  - `/tmp/integranum-validation-py312/bin/python -m pip install -r requirements.txt` -> succès pour NumPy 2.5.5, SciPy 1.18.1, Matplotlib 3.11.2, Streamlit 1.68.0, pandas 3.1.2 et pytest 9.2.0 (et dépendances transitives).
  - `/tmp/integranum-validation-py312/bin/python -m pytest -q` -> **129 passed in 42.44s**.
  - `/tmp/integranum-validation-py312/bin/python -m compileall -q app.py src tests` -> succès.
- **Interface réelle :** Streamlit lancé avec l'installation propre Python 3.12 sur `127.0.0.1:8511`; santé `200 ok`, page `200`. Chrome headless/Playwright a rendu la page, déclenché un calcul réel de `x**2` sur `[0,1]`, parcouru les onglets graphiques, et affiché l'erreur Simpson pour `n=5`. Aucune erreur JavaScript de page observée.
- **Contrôle responsive :** largeur navigateur 900 px -> document/body `scrollWidth=900`, zone principale 600 px et sidebar 300 px. À 390 px -> `scrollWidth=390`, sidebar repliée puis ouverte par le bouton prévu; les champs numériques restent accessibles. Bureau inspecté en capture à 1440 px.
- **Téléchargements via les boutons :**
  - CSV récupéré par l'événement navigateur : `/tmp/integranum-browser-downloads/integranum_resultats.csv`, 580 octets, BOM UTF-8, 13 lignes; ligne de référence SciPy et résultat Simpson présents.
  - PNG récupéré par l'événement navigateur : `/tmp/integranum-browser-downloads/integranum_fonction.png`, 57 805 octets, signature PNG et IHDR valides, 1183 × 630.
- **Captures visuelles :** enregistrées sans écraser les anciennes dans `docs/validation-captures/`, série `final8` : accueil, résultats bureau, erreur Simpson, approximation, convergence, résultats intermédiaires, résultats mobile et sidebar mobile. Les captures de convergence et approximation montrent les courbes et leurs légendes/tableaux.
- **Défauts concrets corrigés durant cette phase :** cartes d'indicateurs qui cassaient les mots à 900 px (mise en grille responsive); résultats précédents encore montrés après une tentative invalide (état de résultat effacé et rendu bloqué sur l'erreur); arguments Streamlit `use_container_width` remplacés par `width="stretch"` pour retirer l'avertissement de dépréciation. Le test d'interface de reprise après erreur a été renforcé, aucun test n'a été supprimé.
- **Vérification finale Python 3.14.4 :** `.venv/bin/python -m pytest -q` -> **129 passed in 45.78s**; `.venv/bin/python -m compileall -q app.py src tests` -> succès.
- **Vérifications visuelles complémentaires :** l'onglet « Courbe de la fonction » affiche la courbe réelle de `x**2` avec légende et zone positive; l'expander des détails a été ouvert et montre le pas `h`, la formule et les étapes. Captures `integranum-desktop-fonction-final8.png` et `integranum-desktop-details-final8.png`.
- **Conclusion de cette phase :** navigateur, graphiques, section de détails, deux téléchargements, installation propre Python 3.12, tests Python 3.12/3.14 et compilation vérifiés. Python 3.11 reste indisponible.

### Parcours pédagogique détaillé — validation finale du 9 décembre 2026

- **Évolutions vérifiées :** navigation Calcul / Détails du calcul / Historique / Aide; représentation LaTeX prudente via AST; paramètres éditables dans la sidebar et bouton **Recalculer**; points échantillonnés depuis les données du moteur; substitutions des méthodes sélectionnées; tableau des résultats et erreurs; graphiques existants réutilisés; restauration des paramètres et détails d'un calcul historique sans nouvel enregistrement.
- **Défaut visuel découvert et corrigé :** la carte Streamlit `metric` tronquait le libellé « Rectangles au point milieu » dans le résumé d'historique. Le libellé est maintenant rendu comme texte de largeur flexible. La capture actualisée `docs/validation-captures/integranum-amelioration-historique.png` montre le nom complet. Le test d'historique et la suite complète ont été rejoués après correction.
- **Parcours navigateur réel :** Chrome/Playwright a affiché l'accueil et la navigation, calculé `x**2`, ouvert les étapes, modifié l'expression en `2*x+1`, recalculé, puis soumis `sqrt(x)` hors domaine. Le message d'erreur était visible et l'ancien résultat restait explicitement identifié comme dernier calcul réussi. L'historique a ensuite restauré un calcul enregistré différent; ses paramètres, les cinq approximations et le détail ont été observés.
- **Captures ajoutées** (anciennes captures conservées) dans `docs/validation-captures/` : `integranum-amelioration-accueil.png`, `integranum-amelioration-details-x2.png`, `integranum-amelioration-parametres-modifies.png`, `integranum-amelioration-recalcul-2x-plus-1.png`, `integranum-amelioration-erreur-ancien-resultat.png`, `integranum-amelioration-etape-points.png`, `integranum-amelioration-etape-methodes.png`, `integranum-amelioration-etape-resultats.png`, `integranum-amelioration-etape-erreurs.png`, `integranum-amelioration-etape-graphiques.png`, `integranum-amelioration-historique.png`, `integranum-amelioration-details-historique.png`, captures détails bureau/intermédiaire/mobile et `integranum-amelioration-mobile-sidebar.png`, plus `integranum-amelioration-aide.png`.
- **Responsive :** Playwright a mesuré le document à 1440 px, 900 px et 390 px; le `scrollWidth` correspond à la largeur du viewport pour les trois tailles. Sur mobile, les trois champs numériques restent accessibles sidebar ouverte. Les tableaux détaillés sont limités à 50 points et le nombre de lignes visibles est réglable.
- **Tests nouveaux :** conversion de présentation (6 tests), parcours de cohérence des points/résultats pour les quatre fonctions demandées, cas UI de modification/recalcul/erreur, reprise du calcul historique, sélection des indices d'aperçu. Aucun test préexistant n'a été supprimé.
- **Suite finale après le dernier changement de code :** `.venv/bin/python -m pytest -q` -> **144 passed, 0 failed** sous Python 3.14.4 (185.05 s); `/tmp/integranum-validation-py312/bin/python -m pytest -q` -> **144 passed, 0 failed** sous Python 3.12.16 (172.99 s).
- **Compilation finale :** `.venv/bin/python -m compileall -q app.py src tests` et `/tmp/integranum-validation-py312/bin/python -m compileall -q app.py src tests` -> succès, code retour 0.
- **Environnements et limites :** `.venv` (Python 3.14.4) n'a pas été remplacé. L'environnement propre temporaire Python 3.12.16 existait déjà et l'installation README avait été vérifiée à la phase précédente. Python 3.11 n'est pas installé et reste non vérifié. Le rendu LaTeX est une mise en forme de l'AST accepté, pas une simplification algébrique.
- **Documents mis à jour :** plan de développement, plan de tests (144 cas), matrice de suivi, guide utilisateur et ce journal. `README.md` décrit déjà la navigation et le parcours; aucune correction supplémentaire n'était nécessaire. `AGENTS.md` et `CAHIER_DES_CHARGES.md` sont inchangés.

### Simplification de l'interface — validation du 9 décembre 2026

- **Structure vérifiée :** la page expose exactement trois onglets horizontaux — **Calcul**, **Étapes du calcul**, **Résultats & graphiques**. La sidebar ne contient plus de navigation ni de paramètres. Le formulaire regroupe équation, intervalle, subdivisions, méthodes et **Calculer**; l'historique est repliable et l'aide est réduite à des aides de champ.
- **Parcours navigateur :** Streamlit a été lancé sur `127.0.0.1:8520`, vérification santé réussie. Chrome/Playwright a effectué un calcul de `x**2` sur `[0,1]`, parcouru les étapes et le tableau, puis remplacé la fonction par `sin(x)` sur `[0,π]`, `n=20`. La référence affichée était 2; les étapes ont montré l'équation et les paramètres sinusoïdaux. L'historique a été ouvert et le calcul enregistré a restauré ses paramètres.
- **Correction issue du contrôle visuel :** le premier rendu après recalcul laissait visibles des figures de `x**2` alors que tableaux et paramètres reflétaient `sin(x)`. L'interface affiche maintenant les octets PNG générés pour le calcul courant (également utilisés pour l'export), avec une identité de conteneur par signature. Après correction, Chrome a montré les axes `[0,π]`, la courbe sinusoïdale et les rectangles `n=20` portant la légende `f(x) = sin(x)`.
- **Erreur et cohérence :** les tests AppTest soumettent une modification puis une expression hors domaine; les résultats précédents restent conservés en session et sont masqués dans les onglets jusqu'à un calcul valide. Le chargement historique passe par le même état moteur sans nouvel enregistrement SQLite.
- **Responsive réellement observé :** à 900 et 390 px, `documentElement.scrollWidth` vaut respectivement 900 et 390 px. Les trois onglets sont visibles en mobile, les champs s'empilent et l'expandeur historique n'ajoute pas de large tableau à faire défiler. Courbe, rectangles et convergence ont été ouverts et observés dans Chrome. Captures finales `integranum-minimal-calcul-initial.png`, `integranum-minimal-etapes-sin.png`, `integranum-minimal-resultats-sin.png`, `integranum-minimal-convergence-sin.png`, `integranum-minimal-historique.png`, `integranum-minimal-historique-charge.png`, `integranum-minimal-900px-calcul.png`, `integranum-minimal-390px-calcul.png`, `integranum-minimal-390px-etapes.png`, `integranum-minimal-390px-resultats.png` et `integranum-minimal-390px-historique.png` dans `docs/validation-captures/`.
- **Tests ciblés :** `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py tests/integration/test_calcul_detaille.py tests/unit/test_methodes.py tests/unit/test_graphiques.py` -> **31 passed**.
- **Suite complète après les changements de code :** `.venv/bin/python -m pytest -q` -> **144 passed, 0 failed** sous Python 3.14.4 (68.94 s); `/tmp/integranum-validation-py312/bin/python -m pytest -q` -> **144 passed, 0 failed** sous Python 3.12.16 (63.86 s).
- **Compilation finale :** `.venv/bin/python -m compileall -q app.py src tests` et `/tmp/integranum-validation-py312/bin/python -m compileall -q app.py src tests` -> succès.
- **Documentation :** README, guide, plan de développement, plan de tests, matrice de suivi et journal alignés sur l'interface à trois onglets. `AGENTS.md` et `CAHIER_DES_CHARGES.md` n'ont pas été modifiés. Les moteurs numériques et leurs formules n'ont pas été modifiés.

### Présentation mathématique académique — validation du 9 décembre 2026

- **Épuration :** retrait de l'introduction décorative, des cartes KPI, des explications répétées, du sélecteur d'exemples et du bouton de réinitialisation. Les trois onglets horizontaux et l'historique repliable restent en place. Aucun code moteur ni formule de calcul n'a été modifié.
- **Étapes visibles :** intégrale, paramètres `a`, `b`, `n`, calcul de `h`, points réellement évalués, formules des seules méthodes sélectionnées, substitutions numériques, résultats et erreurs. Les substitutions utilisent `valeurs_apercu` et les sommes intermédiaires du moteur. Pour `x**2`, `[0,1]`, `n=10`, les sommes vérifiées dans Chrome sont : gauche `2,85`, droite `3,85`, milieu `3,325`, trapèzes intérieur `2,85`, Simpson impairs `1,65` et pairs `1,2`. Les résultats affichés sont respectivement `0,285`, `0,385`, `0,3325`, `0,335` et `0,33333333`, conformes aux résultats moteur.
- **Grand `n` :** l'aperçu des points affiche les cinq premiers et cinq derniers éléments avec le nombre total; les sommes complètes restent celles du moteur. Les nombres dans les tableaux utilisent une virgule décimale.
- **Résultats et figures :** suppression du tracé isolé redondant; un sélecteur pilote le grand graphique de construction géométrique. La convergence demeure repliée en vue secondaire. Le tableau comparatif présente les cinq champs demandés et le CSV reste disponible; le PNG exporte la figure d'approximation sélectionnée.
- **Chrome/Playwright :** serveur Streamlit réellement démarré sur `127.0.0.1:8521`; calcul puis recalcul `x**2` vers `sin(x)` parcourus. Les trois onglets, les formules KaTeX, les substitutions, le tableau et le graphique ont été observés. `documentElement.scrollWidth` vaut 900 à 900 px et 390 à 390 px. Captures créées/actualisées dans `docs/validation-captures/` : `integranum-academique-etapes-x2-desktop.png`, `integranum-academique-etapes-methodes.png`, `integranum-academique-resultats-desktop.png`, ainsi que les captures `integranum-academique-{etapes,resultats}-{900px,390px}.png`.
- **Tests ciblés :** `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py tests/integration/test_calcul_detaille.py` -> **16 passed**.
- **Tests complets après la dernière modification :** `.venv/bin/python -m pytest -q` -> **145 passed, 0 failed en 61.51 s** sous Python 3.14.4; `/tmp/integranum-validation-py312/bin/python -m pytest -q` -> **145 passed, 0 failed en 56.23 s** sous Python 3.12.16.
- **Compilation :** `.venv/bin/python -m compileall -q app.py src tests` et `/tmp/integranum-validation-py312/bin/python -m compileall -q app.py src tests` -> succès.
- **Documentation :** README et guide utilisateur décrivent l'affichage mathématique, le tableau et le graphique unique. `PLAN_DE_TESTS.md` contient les scénarios ajoutés. `AGENTS.md` et `CAHIER_DES_CHARGES.md` sont inchangés.

### Lot 1 — saisie et aperçu de l'équation — 9 décembre 2026

- **Changements :** labels des trois vues renommés; formulaire remplacé par des widgets directs; équation et intégrale LaTeX mises à jour pendant la saisie; liste d'exemples rapides reliée aux champs et description; expandeur concis sur la syntaxe et les fonctions autorisées.
- **Tolérance de syntaxe :** `^` est normalisé en `**`; `ln(...)` en `log(...)` avant `ast.parse`. L'évaluateur et la liste blanche AST restent inchangés. Le message pour `2x` précise désormais d'écrire `2*x`.
- **Tests ciblés :** `python -m pytest -q tests/unit/test_fonctions.py tests/unit/test_presentation.py tests/integration/test_app_streamlit.py` -> **89 passed, 0 failed**.
- **Suite complète :** `python -m pytest -q` dans `.venv` (Python 3.14.4) -> **156 passed, 0 failed en 35.01 s**.
- **Limite de ce lot :** la navigation reste basée sur `st.tabs`; son remplacement par un contrôle d'état et le passage automatique à la vue pas à pas sont prévus au lot 2.

### Lot 2 — navigation par état et parcours pas à pas — 9 décembre 2026

- **Navigation :** `st.tabs` a été remplacé par un `st.radio` horizontal lié à `st.session_state`. Le bouton Calculer ouvre la vue 2 après succès et revient à la vue 1 après échec. Les boutons de résumé rouvrent la saisie. Un résultat n'est présenté que si sa signature correspond encore aux paramètres visibles.
- **Démarche :** l'étape 2 présente sept sections numérotées, chacune introduite par une phrase. L'étape 7 affiche une courbe issue de `tracer_fonction`, puis la figure géométrique de la méthode choisie. Les étapes de calcul réutilisent les valeurs du moteur.
- **État vide/erreur :** avant calcul ou après erreur, les vues 2 et 3 affichent le message demandé avec un bouton de retour vers la saisie; un résultat précédent n'est pas présenté comme le résultat courant.
- **Tests ciblés :** `python -m pytest -q tests/integration/test_app_streamlit.py tests/integration/test_calcul_detaille.py tests/unit/test_graphiques.py` -> **27 passed, 0 failed**.
- **Suite complète :** `python -m pytest -q` dans `.venv` (Python 3.14.4) -> **157 passed, 0 failed en 41.73 s**.

### Lot 3 — lisibilité numérique — 10 décembre 2026

- **Format des résultats :** approximations, erreurs, pourcentages, historiques, tables de convergence et graduations graphiques utilisent désormais une virgule décimale; les tableaux concernés utilisent jusqu'à huit chiffres significatifs.
- **Charte :** le fichier `.streamlit/config.toml` possède déjà les couleurs contractuelles (`#2563EB`, `#F5F7FB`, `#FFFFFF`, `#172033`). La palette des graphiques correspond aux couleurs définies dans le cahier des charges; aucun changement décoratif supplémentaire n'a été nécessaire.
- **Tests ciblés :** `source .venv/bin/activate && python -m pytest -q tests/integration/test_app_streamlit.py tests/unit/test_graphiques.py tests/unit/test_exports.py` -> **24 passed, 0 failed en 47.89 s** sous Python 3.14.4.
- **Suite complète :** `source .venv/bin/activate && python -m pytest -q` -> **157 passed, 0 failed en 49.54 s** sous Python 3.14.4.

### Lot 4 — documentation et inventaire des captures — 10 décembre 2026

- **Documents alignés :** `AGENTS.md` §9 et la section de présentation de `CAHIER_DES_CHARGES.md` décrivent les trois vues horizontales, sans barre latérale de paramètres. Le cahier des charges précise également les tolérances `^` et `ln` tout en conservant explicitement la liste blanche AST.
- **Guides :** README et guide utilisateur reprennent les libellés actuels, l'aperçu LaTeX en direct, les raccourcis de saisie, le parcours et la numérotation corrigée. Le guide contient zéro capture intégrée (donc respecte la limite maximale de trois).
- **Contrôle documentaire :** script Python vérifiant les trois intitulés, la mise à jour des règles de navigation, la mention des protections `eval()`/`exec()`, la numérotation des exemples README (1 à 7) et le compte des images -> **PASS**; une première assertion locale mal formée a échoué, a été corrigée, puis le contrôle a réussi.
- **Suite après les modifications documentaires :** `source .venv/bin/activate && python -m pytest -q` -> **157 passed, 0 failed en 35.24 s** sous Python 3.14.4.
- **Captures :** inventaire du dossier `docs/validation-captures/` = **114 PNG**. Aucun fichier n'a été supprimé. Liste de six captures candidates à soumettre à l'utilisateur : `integranum-academique-etapes-x2-desktop.png`, `integranum-academique-etapes-methodes.png`, `integranum-academique-resultats-desktop.png`, `integranum-academique-etapes-390px.png`, `integranum-academique-resultats-390px.png`, `integranum-academique-etapes-900px.png`. Leur suppression éventuelle reste en attente d'accord explicite.

### Recentrage de l'interface et graphique unique — validation du 10 décembre 2026

- **Interface :** les deux vues visibles sont **1. Équation et paramètres** et **2. Calcul et résultat**. Le formulaire ne répète plus l'équation en LaTeX; son champ d'expression utilise le tiers de la largeur relative et les champs numériques restent fixés à 150 px. Aucun panneau ni bouton d'historique n'est présent; les modules SQLite et la base existante ne sont pas supprimés.
- **Calcul :** la seconde vue présente ensemble l'expression, l'intégrale, le pas, les points moteur, les formules/substitutions, le tableau des résultats et les exports CSV/PNG. Les cinq méthodes et les règles de validation restent inchangées.
- **Graphique :** une seule figure est rendue; elle superpose la courbe, les zones signées de l'intégrale et la construction de la méthode sélectionnée. L'intervalle horizontal est strictement `[a,b]`; les tests couvrent les zones positives et négatives sur `sin(x)-0.3` et les cinq méthodes.
- **Tests ciblés :** `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py tests/integration/test_calcul_detaille.py tests/unit/test_graphiques.py` -> **28 passed, 0 failed en 26.86 s**.
- **Suite complète :** `.venv/bin/python -m pytest -q` -> **158 passed, 0 failed en 22.78 s** sous Python 3.14.4. `.venv/bin/python -m compileall -q app.py src tests` -> succès.
- **Démarrage réel :** `.venv/bin/streamlit run app.py --server.headless true --server.port 8543 --server.address 127.0.0.1 --browser.gatherUsageStats false`; `/_stcore/health` -> HTTP 200 (`ok`), `/` -> HTTP 200 (7 863 octets).
- **Limite visuelle :** Playwright et Selenium ne sont pas installés; aucun contrôle navigateur ni capture aux largeurs bureau/390 px n'a été effectué dans cette session. Les vérifications responsive demeurent à confirmer visuellement; les tests `AppTest` passent.
- **Documents actualisés :** `README.md`, `docs/GUIDE_UTILISATEUR.md`, `docs/PLAN_DE_DEVELOPPEMENT.md`, `docs/PLAN_DE_TESTS.md` et ce journal. `AGENTS.md`, `CAHIER_DES_CHARGES.md`, le moteur numérique, le parseur et la base SQLite n'ont pas été modifiés.

### Lot 1 — navigation et retrait de l'enregistrement historique — 10 décembre 2026

- **Navigation :** l'application conserve exactement les deux libellés demandés dans le `st.radio` horizontal lié à `st.session_state`; le callback du calcul sélectionne déjà la vue 2 après succès et la vue 1 après erreur. L'état vide de la vue 2 conserve son bouton de retour vers la saisie.
- **Historique :** supprimés de `app.py` l'import et l'appel d'écriture `enregistrer_calcul`; ni `src/integranum/historique.py`, ni les tests unitaires SQLite, ni les bases existantes n'ont été supprimés. Le test d'interface confirme qu'un calcul ne crée aucune base dans son répertoire temporaire.
- **Tests :** `python -m pytest -q` sans activation a échoué car la commande `python` n'est pas présente dans le `PATH`; `source .venv/bin/activate && python -m pytest -q` -> **158 passed, 0 failed en 27.54 s** sous Python 3.14.4.

### Lot 2 — saisie compacte et méthode principale — 10 décembre 2026

- **Formulaire :** sélecteur d'exemples, colonnes réduites, incréments `1` pour `a`, `b` et `n`, formats compacts, choix unique de méthode avec Simpson par défaut et comparaison décochée. Les champs restent hors de tout `st.form`.
- **Aperçu et aide :** aperçu LaTeX réactif aux bornes et à la fonction, rappel visible de `n`, messages d'expression/bornes invalides, avertissement immédiat lorsque Simpson est choisie avec `n` impair, et aide contenant les cinq formes demandées et les fonctions autorisées. Le parseur demeure inchangé et conserve sa liste blanche, `^`, `ln` et le message pour `2x`.
- **Tests AppTest :** `source .venv/bin/activate && python -m pytest -q tests/integration/test_app_streamlit.py` -> **21 passed, 0 failed en 25.05 s**.
- **Suite complète après lot 2 :** `source .venv/bin/activate && python -m pytest -q` -> **161 passed, 0 failed en 39.42 s** sous Python 3.14.4.

### Lot 3 — parcours principal et comparaison facultative — 10 décembre 2026

- **Parcours principal :** barre récapitulative avec la méthode retenue; étapes 1 à 7 sans choix de méthode secondaire. Les erreurs absolue et relative sont affichées avec les substitutions numériques; une référence nulle produit « Non définie » sans division par zéro.
- **Graphiques :** l'étape 7 montre séparément la fonction avec aire algébrique puis la construction de la méthode retenue. La comparaison, l'étude de convergence et les exports CSV/PNG sont uniquement générés dans l'expandeur facultatif après activation de la case.
- **AppTest ciblés :** `source .venv/bin/activate && python -m pytest -q tests/integration/test_app_streamlit.py` -> **26 passed, 0 failed en 42.97 s**; cinq méthodes vérifiées dans le parcours individuel.
- **Suite complète après lot 3 :** `source .venv/bin/activate && python -m pytest -q` -> **166 passed, 0 failed en 57.83 s** sous Python 3.14.4.

### Lot 4 — documents et validation finale — 10 décembre 2026

- **Documents mis à jour :** `AGENTS.md` §9, `CAHIER_DES_CHARGES.md`, `README.md`, `docs/GUIDE_UTILISATEUR.md`, `docs/PLAN_DE_DEVELOPPEMENT.md`, `docs/PLAN_DE_TESTS.md` et ce journal. Le cahier des charges indique deux vues, aucune barre latérale, F10 Comparaison « Facultative » et aucun historique dans l'interface; les conventions mathématiques restent inchangées.
- **AppTest ciblés :** `source .venv/bin/activate && python -m pytest -q tests/integration/test_app_streamlit.py` -> **27 passed, 0 failed en 33.30 s**. Le contrôle complémentaire de substitution numérique a d'abord échoué sur une attente de format scientifique dans le test; l'assertion a été adaptée au LaTeX réellement rendu et le cas isolé a ensuite passé.
- **Suite finale :** `source .venv/bin/activate && python -m pytest -q` -> **167 passed, 0 failed en 39.67 s** sous Python 3.14.4.
- **Démarrage réel :** nouvelle instance `.venv/bin/streamlit run app.py --server.headless true --server.port 8544 --server.address 127.0.0.1 --browser.gatherUsageStats false`; `/_stcore/health` -> `ok`, page principale -> HTTP 200. L'instance de vérification a été arrêtée après le contrôle.
- **Contrôle visuel :** vérification de disponibilité par import : Playwright, Selenium et Pyppeteer absents. Aucune navigation réelle ou mesure de largeur d'écran n'a été effectuée; le contrôle bureau/390 px demeure à faire.
- **Captures :** l'inventaire du dossier reste à **114 PNG**. Aucun fichier n'a été supprimé. Les six candidats proposés (`integranum-academique-etapes-x2-desktop.png`, `integranum-academique-etapes-methodes.png`, `integranum-academique-resultats-desktop.png`, `integranum-academique-etapes-390px.png`, `integranum-academique-resultats-390px.png`, `integranum-academique-etapes-900px.png`) illustrent une ancienne interface à trois vues; leur conservation ou suppression attend l'accord explicite de l'utilisateur.
- **Rappel utilisateur :** lors de la création de l'archive du projet, exclure `.venv`, `__pycache__` et `.pytest_cache`.

### Puissances lisibles et rendu mathématique — validation du 10 décembre 2026

- **Saisie et sécurité :** `normaliser_expression` traduit les chiffres exposants Unicode (`⁰`–`⁹`, y compris les suites telles que `¹⁰`) en puissances avant `ast.parse`. La liste blanche AST n'a pas été modifiée; les tests confirment que les appels interdits et accès attributaires restent rejetés.
- **Présentation :** le champ initial et les exemples sont présentés avec `^`; l'aperçu et le récapitulatif réutilisent `expression_vers_latex` et `st.latex`. Les légendes de la courbe et des figures d'approximation utilisent le mathtext vérifié; si son analyse échoue, elles retombent sur une notation textuelle lisible. Le CSV exporte `x^2` au lieu de `x**2`.
- **Fichiers concernés :** `src/integranum/fonctions.py`, `src/integranum/presentation.py`, `src/integranum/graphiques.py`, `app.py`, tests unitaires/intégration de ces composants, `docs/PLAN_DE_TESTS.md` et ce journal. `AGENTS.md` et `CAHIER_DES_CHARGES.md` n'ont pas été modifiés.
- **Échecs intermédiaires et corrections :** un premier ciblage a compté à tort les marqueurs Markdown de gras comme une expression visible (`5 passed, 3 failed`); l'assertion a été restreinte à la forme brute `x**2`, puis le ciblage a passé (`8 passed`). Un premier passage complet a ensuite eu un échec sur une attente obsolète du défaut interne (`x**2`); celle-ci a été actualisée à `x^2` et le test isolé a passé.
- **Couverture exhaustive ajoutée :** tests unitaires pour chaque exposant Unicode de `⁰` à `⁹` et pour sa conversion vers une notation texte lisible (`x²` -> `x^2`). `source .venv/bin/activate && python -m pytest -q tests/unit/test_fonctions.py tests/unit/test_presentation.py` -> **89 passed**.
- **Vérifications finales :** `source .venv/bin/activate && python -m pytest -q tests/unit/test_graphiques.py` -> **8 passed**; après l'ajout des tests Unicode, `source .venv/bin/activate && python -m pytest -q` -> **188 passed, 0 failed en 74.45 s** sous Python 3.14.4. Le PNG des figures est généré durant les tests. Aucun contrôle navigateur/visuel de l'interface Streamlit n'a été exécuté dans ce lot.

### En-tête, titre des paramètres et indicateur de chargement — validation du 11 décembre 2026

- **Écarts corrigés par rapport au cahier des charges :** §7.4 en-tête (le sous-titre n'apparaissait que dans l'onglet du navigateur et la phrase d'objectif était absente), §7.4 titre « Paramètres du calcul » absent de la vue 1, §7.6 aucun état de chargement pendant le calcul.
- **Modifications :** `app.py` affiche sous « IntegraNum » le sous-titre et une phrase d'objectif (constantes `SOUS_TITRE_APPLICATION` et `PHRASE_OBJECTIF_APPLICATION`, le titre de l'onglet navigateur réutilise la première), ajoute `st.subheader("Paramètres du calcul")` en tête de la vue 1 et entoure l'appel au moteur de `st.spinner("Calcul en cours…")`. Aucun code moteur, aucune formule ni règle de validation n'a été modifié.
- **Tests ajoutés :** `test_en_tete_et_titre_parametres_conformes_au_cahier_des_charges` et `test_indicateur_de_chargement_pendant_le_calcul` dans `tests/integration/test_app_streamlit.py`. Contrôle de mutation : en retirant temporairement le spinner, le second test échoue (`1 failed`), puis le code a été restauré.
- **Tests ciblés :** `.venv/bin/python -m pytest -q tests/integration/test_app_streamlit.py` -> **32 passed, 0 failed en 55.42 s**.
- **Suite complète :** `.venv/bin/python -m pytest -q` -> **190 passed, 0 failed en 52.84 s** sous Python 3.13.5; `.venv/bin/python -m compileall -q app.py src tests` -> succès.
- **Limites :** aucun contrôle visuel navigateur (bureau/390 px) n'a été effectué dans ce lot; le spinner n'est visible que pendant un calcul suffisamment long. Python 3.11 reste non testé.

### Taille des graphiques — validation du 11 décembre 2026

- **Demande :** graphiques jugés trop grands sur un écran d'ordinateur (ils occupaient toute la largeur de la page en mise en page `wide`).
- **Modification :** `app.py` remplace `width="stretch"` par la constante `LARGEUR_GRAPHIQUE_PX = 720` pour les trois affichages `st.image` (courbe, approximation, figures exportables). Sous Streamlit 1.68.0, une largeur entière est réduite à celle du conteneur si l'écran est plus étroit : l'affichage téléphone n'est pas dégradé. Les figures Matplotlib (taille, résolution, export PNG) ne sont pas modifiées.
- **Test ajouté :** `test_graphiques_affiches_avec_largeur_limitee`. Contrôle de mutation : avec `LARGEUR_GRAPHIQUE_PX = "stretch"`, le test échoue (`1 failed`), puis la valeur 720 a été restaurée.
- **Suite complète :** `.venv/bin/python -m pytest -q` -> **191 passed, 0 failed en 70.94 s** sous Python 3.13.5.
- **Limite :** le rendu à 720 px n'a été vérifié visuellement que par l'utilisateur dans son navigateur; aucune mesure automatisée navigateur.

### Centrage des graphiques — validation du 11 décembre 2026

- **Demande :** après la limitation à 720 px, les graphiques restaient alignés à gauche de la page.
- **Modification :** nouvelle fonction `_afficher_image_centree` dans `app.py`, utilisée par les trois affichages de graphiques (courbe, approximation, figures exportables). Elle place l'image dans `st.container(horizontal_alignment="center")` (Streamlit 1.68.0) avec la largeur `LARGEUR_GRAPHIQUE_PX`, en conservant la clé de rendu propre au calcul.
- **Test :** `test_graphiques_affiches_avec_largeur_limitee` vérifie en plus qu'il y a autant de conteneurs centrés que d'images. Contrôle de mutation : sans `horizontal_alignment="center"`, le test échoue (`1 failed`), puis le centrage a été restauré.
- **Suite complète :** `.venv/bin/python -m pytest -q` -> **191 passed, 0 failed en 71.90 s** sous Python 3.13.5.
- **Limite :** rendu visuel à confirmer par l'utilisateur dans le navigateur; les légendes texte et boutons de téléchargement restent alignés à gauche.
