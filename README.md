# IntegraNum

**IntegraNum** est une application web pédagogique développée en Python avec Streamlit permettant de calculer et visualiser des intégrales définies sur un intervalle borné `[a, b]` à l'aide de cinq méthodes d'intégration numérique, puis d'évaluer la précision des résultats par rapport à une référence numérique.

## Objectifs

- Comprendre les étapes du calcul et évaluer la précision des méthodes numériques classiques.
- Visualiser géométriquement les approximations (rectangles, trapèzes, paraboles de Simpson).
- Manipuler des expressions mathématiques dans un environnement sûr et guidé.

## Fonctionnalités

- **Saisie sécurisée de fonctions** : analyse syntaxique via `ast` et liste blanche explicite (sans `eval()` ni `exec()`), détection des erreurs de domaine, divisions par zéro et débordements.
- **Cinq méthodes d'intégration numérique** (vectorisées avec NumPy) :
  - Rectangles à gauche
  - Rectangles à droite
  - Rectangles au point milieu
  - Méthode composite des trapèzes
  - Méthode composite de Simpson (avec vérification stricte de `n` pair)
- **Valeur de référence numérique** : calculée via `scipy.integrate.quad` avec gestion des avertissements.
- **Résultat principal** : approximation de la méthode choisie, référence numérique SciPy et erreurs absolue et relative substituées; l'erreur relative est « Non définie » si la référence est nulle.
- **Graphiques du parcours** : courbe de la fonction et aire algébrique, puis construction géométrique de la méthode choisie.
- **Comparaison facultative** : tableau comparatif, convergence et exports CSV/PNG uniquement si l'utilisateur active la case dédiée.
- **Démonstration numérique** : formule de la méthode choisie, substitutions issues des valeurs et sommes du moteur, et aperçu des points d'évaluation.
- **Navigation en deux vues horizontales** : **1. Équation et paramètres** et **2. Calcul et résultat**.
- **Saisie compacte** : expression, bornes, subdivisions, une méthode principale (Simpson par défaut) et bouton **Calculer**; la case de comparaison est décochée par défaut. `^` est accepté comme puissance et `ln` comme alias de `log`.
- **Parcours détaillé** : le second onglet réunit l'équation, l'intégrale, les paramètres et le pas, les points échantillonnés par le moteur, les substitutions, les résultats et le graphique.
- **Historique retiré de l'interface** : aucune entrée n'est enregistrée par l'application; le module SQLite et les fichiers de données existants sont conservés.
- **Recalcul contrôlé** : les entrées sont modifiables dans le premier onglet; une erreur est signalée et les résultats antérieurs ne sont pas présentés comme actuels.

## Technologies utilisées

- **Python** (`pyproject.toml` déclare Python >= 3.11 ; vérifications réalisées sous Python 3.12.16 dans un environnement temporaire propre et Python 3.14.4 dans `.venv`). Python 3.11 n'est pas installé sur le poste et n'a pas été testé.
- **Streamlit** (interface web)
- **NumPy** (calculs vectorisés)
- **SciPy** (`scipy.integrate.quad` pour la valeur de référence)
- **Matplotlib** (graphiques et exports PNG)
- **pytest** (tests unitaires et d'intégration)
- **SQLite** (module interne d'historique conservé, non exposé dans l'interface)

## Prérequis

- Python 3.11 ou supérieur (versions réellement testées : Python 3.12.16 et 3.14.4)
- `pip` et `venv`

## Installation et environnement virtuel

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Lancement de l'application

Une fois l'environnement virtuel activé :

```bash
streamlit run app.py
```

L'application s'ouvre automatiquement dans votre navigateur (par défaut à l'adresse `http://localhost:8501`).

## Exécution des tests

```bash
python -m pytest
```

Pour une sortie compacte :

```bash
python -m pytest -q
```

## Exemples d'utilisation

1. Dans **1. Équation et paramètres**, saisissez par exemple `exp(-x^2)` avec `a = -1`, `b = 1`, `n = 10`.
2. Choisissez une méthode (Simpson par défaut) et cliquez sur **Calculer**; la vue **2. Calcul et résultat** s'ouvre.
3. Suivez l'équation, l'intégrale, le pas, les points et substitutions produits par le moteur, puis le résultat et les erreurs face à la référence numérique SciPy.
4. L'étape graphique présente la fonction et son aire, puis l'approximation géométrique. Activez **Comparer avec les autres méthodes** avant le calcul pour afficher aussi le tableau, la convergence et les exports CSV/PNG.
5. Si Simpson est sélectionnée, saisissez un `n` impair (ex. `n = 5`) pour voir l'avertissement immédiat; le calcul sera refusé sans modifier la valeur.

## Structure du projet

```text
calcule-numerique/
├── AGENTS.md
├── CAHIER_DES_CHARGES.md
├── README.md
├── requirements.txt
├── pyproject.toml
├── .gitignore
├── app.py
├── .streamlit/
│   └── config.toml
├── src/
│   └── integranum/
│       ├── __init__.py
│       ├── fonctions.py
│       ├── presentation.py
│       ├── validation.py
│       ├── methodes.py
│       ├── reference.py
│       ├── erreurs.py
│       ├── graphiques.py
│       └── historique.py
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── test_fonctions.py
│   │   ├── test_validation.py
│   │   ├── test_methodes.py
│   │   ├── test_reference.py
│   │   ├── test_erreurs.py
│   │   ├── test_graphiques.py
│   │   └── test_historique.py
│   └── integration/
│       ├── test_calcul_complet.py
│       ├── test_calcul_detaille.py
│       └── test_app_streamlit.py
└── docs/
    ├── PLAN_DE_DEVELOPPEMENT.md
    ├── PLAN_DE_TESTS.md
    ├── JOURNAL_VALIDATION.md
    └── GUIDE_UTILISATEUR.md
```
# calculenum
