# Plan de développement — IntegraNum

## 1. Résumé de l'audit (Lot 0)

- **État réellement inspecté le 9 décembre 2026 :** les sources `app.py`, `src/integranum/`, les tests unitaires et d'intégration, le README et les quatre documents de suivi étaient déjà présents. Le répertoire `.git` existe mais est vide : aucune métadonnée Git exploitable n'est disponible. Le précédent texte qui décrivait un dossier ne contenant que les deux références était incorrect et a été retiré.
- **Documents de référence :** `AGENTS.md` et `CAHIER_DES_CHARGES.md` sont à la racine et ont été lus intégralement. Aucune modification n'a été apportée à ces deux documents.
- **Environnement vérifié :** `.venv/bin/python` Python `3.14.4` et environnement temporaire indépendant Python `3.12.16`; versions des dépendances et résultats des tests dans `docs/JOURNAL_VALIDATION.md`. Python 3.11 reste indisponible.
- **Périmètre de cette finalisation :** audit de l'existant, suite complète, vérification navigateur réelle des parcours et téléchargements, installation propre, tests de compatibilité réalisables, corrections limitées à des défauts constatés et traçabilité.

## 2. Architecture cible

```text
calcule-numerique/
├── AGENTS.md
├── CAHIER_DES_CHARGES.md
├── README.md
├── requirements.txt
├── pyproject.toml
├── .gitignore
├── app.py
├── src/
│   └── integranum/
│       ├── __init__.py
│       ├── fonctions.py      # Parseur AST sécurisé (liste blanche) et évaluation NumPy
│       ├── validation.py     # Validation des bornes, n, méthodes et expressions
│       ├── methodes.py       # 5 méthodes d'intégration + détails intermédiaires
│       ├── presentation.py   # Conversion sûre d'expressions autorisées vers LaTeX
│       ├── reference.py      # Référence numérique via scipy.integrate.quad
│       ├── erreurs.py        # Erreurs absolue, relative et étude de convergence
│       ├── graphiques.py     # Figures Matplotlib (fonction, approximations, convergence)
│       └── historique.py     # Historique local SQLite (facultatif, après stabilisation)
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── test_fonctions.py
│   │   ├── test_validation.py
│   │   ├── test_methodes.py
│   │   ├── test_reference.py
│   │   ├── test_erreurs.py
│   │   └── test_graphiques.py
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

## 3. Découpage par lots et critères de sortie

| Lot | État observé le 9 décembre 2026 | Preuve / limite |
|---|---|---|
| Lot 0 — Audit | Réalisé | Inspection des sources, tests, configuration et documents. Répertoire Git vide. |
| Lot 1 — Fondations | Implémenté et couvert | `fonctions.py`, `validation.py`; couverts par la suite complète de 144 tests. |
| Lot 2 — Moteur numérique | Implémenté et couvert | Cinq méthodes, étapes, tests de cas exacts et `n=100000`; couverts par la suite complète de 144 tests. |
| Lot 3 — Référence et erreurs | Implémenté et couvert | SciPy `quad`, erreurs et convergence; couverts par la suite complète de 144 tests. |
| Lot 4 — Graphiques | Implémenté et couvert par tests automatisés | Figures Matplotlib et encodage PNG vérifiés par les tests. |
| Lot 5 — Interface Streamlit | Implémentée et vérifiée dans Chrome/Playwright | Calcul réel, tableau, erreur Simpson et affichage responsive inspectés; captures dans `docs/validation-captures/`. |
| Lot 6 — Compléments et documentation | Vérifiés | Exemples, exports CSV/PNG, historique SQLite (dont erreurs d'accès), README et guide présents; contenu CSV couvert par `tests/unit/test_exports.py`. |
| Lot 7 — Validation finale | Vérifié sur les environnements disponibles | 144 tests réussis sous Python 3.12.16 et 3.14.4 après ajout du parcours détaillé; compilation et installation propre validées; Python 3.11 indisponible. |

## 4. Simplification de l'interface — 9 décembre 2026

- La navigation principale est désormais limitée à **Calcul / Étapes du calcul / Résultats & graphiques**, affichés sous forme de trois onglets horizontaux. L'historique SQLite reste dans un expandeur compact du formulaire; les indications d'aide sont proches des champs concernés.
- Le formulaire regroupe l'exemple facultatif, l'équation, les bornes, `n`, les cinq méthodes et le bouton **Calculer**. Après succès, les deux onglets suivants utilisent le même résultat validé. Après échec, les résultats antérieurs restent en session mais sont masqués.
- L'onglet des étapes se limite à la fonction/intégrale, aux paramètres, aux points issus du moteur et aux formules/substitutions des méthodes sélectionnées. L'onglet des résultats affiche la référence, la comparaison, les erreurs, la courbe et une approximation; la convergence reste repliée.
- Les figures affichées proviennent désormais du PNG généré pour le résultat courant. Chrome a confirmé que la courbe et l'approximation passent de `x**2` à `sin(x)` après recalcul; l'historique restaure les champs dans le formulaire.
- Tests d'interface adaptés à la structure tabulée; la suite comporte 144 tests. Validation Chrome/Playwright aux largeurs 900 et 390 px, puis exécution de toute la suite et compilation sur Python 3.14.4 et 3.12.16. Résultats et captures consignés dans `JOURNAL_VALIDATION.md`.

## 5. Interface recentrée sur le calcul — état du 10 décembre 2026

- **Navigation et saisie :** deux vues — **1. Équation et paramètres** et **2. Calcul et résultat** — pilotées par l'état de session. La saisie compacte propose une méthode principale (Simpson par défaut), un aperçu LaTeX réactif et une comparaison décochée par défaut.
- **Parcours principal :** sept étapes dans la deuxième vue, de la fonction et des points moteur aux substitutions, au résultat/erreurs et à deux graphiques (fonction/aire puis approximation). Le bloc comparatif, la convergence et les exports sont facultatifs.
- **Historique :** aucune interface ni écriture SQLite depuis l'application; le module, ses tests et les bases existantes sont conservés.
- **Documentation de référence :** `AGENTS.md` §9 et `CAHIER_DES_CHARGES.md` décrivent désormais les deux vues, l'absence de barre latérale, la comparaison facultative et le retrait de l'historique de l'interface.
- **Validation :** les résultats de la suite et l'état du contrôle visuel pour ce lot sont consignés dans `JOURNAL_VALIDATION.md` et la section 12 du plan de tests.
