# AGENTS.md — Règles de développement pour IntegraNum

Ce fichier est le guide obligatoire de tout agent IA ou développeur qui intervient dans ce dépôt. Il complète `CAHIER_DES_CHARGES.md`, qui reste la référence fonctionnelle, mathématique et graphique du projet.

## 1. Mission

Construire une application web pédagogique nommée **IntegraNum**, permettant de calculer, comparer et visualiser des intégrales définies par différentes méthodes numériques.

Le résultat attendu est un projet réellement exécutable, testé et documenté. Ne te contente pas de créer une maquette ou des fichiers contenant du code incomplet.

## 2. Ordre de priorité des documents

Avant toute modification :

1. Lire intégralement ce fichier `AGENTS.md`.
2. Lire `CAHIER_DES_CHARGES.md`.
3. Lire les plans de développement et de tests s'ils existent.
4. Examiner le contenu réel du dépôt, les fichiers existants et l'état Git.
5. Identifier les fonctionnalités déjà réalisées avant d'en ajouter.

En cas de contradiction, respecter le cahier des charges pour les besoins et les règles mathématiques. Signaler toute contradiction réelle au lieu de choisir arbitrairement.

## 3. Règles impératives

- Ne pas inventer de fonctionnalités et ne pas élargir le périmètre sans nécessité.
- Ne pas remplacer une fonctionnalité existante qui fonctionne sans raison démontrée.
- Ne pas supprimer de fichiers, de données ou de travaux de l'utilisateur sans autorisation.
- Ne pas écraser une configuration existante sans l'avoir examinée et sauvegardée si nécessaire.
- Ne pas déclarer une tâche terminée si elle n'a pas été exécutée et vérifiée.
- Ne pas prétendre qu'un test passe sans avoir lancé la commande correspondante.
- Ne pas cacher un échec de test, un avertissement important ou une limitation.
- Ne pas laisser de fonctions essentielles sous forme de `pass`, de faux résultats, de valeurs codées en dur ou de simples TODO.
- Ne pas utiliser `eval()` ou `exec()` pour interpréter une expression mathématique.
- Ne pas mélanger les calculs mathématiques avec le code de l'interface.
- Ne pas ajouter de comptes utilisateurs, d'authentification, de rôles, de déploiement complexe ou de base de données obligatoire : ces éléments sont hors périmètre initial.
- Préférer une solution simple, lisible, maintenable et adaptée à un projet académique.

## 4. Méthode de travail obligatoire

Travaille par lots. Pour chaque lot :

1. Définir les fichiers concernés et le résultat attendu.
2. Examiner le code existant avant de modifier.
3. Implémenter une fonctionnalité complète, pas seulement son apparence.
4. Ajouter ou mettre à jour les tests correspondants.
5. Lancer les tests ciblés.
6. Corriger toutes les régressions causées par les changements.
7. Relancer les tests concernés.
8. Mettre à jour `docs/JOURNAL_VALIDATION.md`.
9. Passer au lot suivant seulement lorsque le lot courant est stable.

Ne reporte pas tous les tests à la fin.

### Lots recommandés

- **Lot 0 — Audit :** état du dépôt, environnement, dépendances et plan de réalisation.
- **Lot 1 — Fondations :** structure, parseur AST sécurisé, validations.
- **Lot 2 — Moteur numérique :** rectangles gauche/droite/milieu, trapèzes, Simpson.
- **Lot 3 — Référence et erreurs :** SciPy, erreur absolue, erreur relative et cas limites.
- **Lot 4 — Interface :** formulaire, contrôles, tableau de résultats et messages.
- **Lot 5 — Graphiques :** fonction, approximations et convergence.
- **Lot 6 — Finitions :** exemples, détails intermédiaires, documentation et options facultatives.
- **Lot 7 — Validation finale :** tests complets, lancement réel et bilan.

## 5. Architecture et séparation des responsabilités

Respecter une séparation claire :

- `app.py` : interface Streamlit et orchestration ;
- `fonctions.py` : analyse AST et évaluation sûre des fonctions ;
- `validation.py` : validation des paramètres ;
- `methodes.py` : formules d'intégration numérique ;
- `reference.py` : calcul de référence avec SciPy ;
- `erreurs.py` : erreurs absolue et relative ;
- `graphiques.py` : figures Matplotlib ;
- `historique.py` : facultatif, uniquement si le cœur du projet est stable.

Les noms de fichiers, variables, fonctions et libellés visibles doivent être en français lorsque cela reste naturel et cohérent. Les noms techniques imposés par Python et les bibliothèques peuvent rester en anglais.

Les fonctions du moteur doivent être testables indépendamment de Streamlit.

## 6. Règles mathématiques non négociables

Respecter les formules et définitions du cahier des charges.

- `h = (b-a)/n`.
- Rectangles à gauche : points `x_0` à `x_(n-1)`.
- Rectangles à droite : points `x_1` à `x_n`.
- Rectangles au milieu : `x_i + h/2`.
- Trapèzes composites : extrémités avec poids 1, points intérieurs avec poids 2, facteur `h/2`.
- Simpson composite : facteur `h/3`, coefficients alternés 4 et 2 pour les points intérieurs.
- Simpson exige `n` pair. Si `n` est impair, afficher une erreur claire ; ne pas modifier automatiquement la valeur saisie.
- La valeur calculée par `scipy.integrate.quad` est une **valeur de référence numérique**, pas une valeur exacte garantie.
- Erreur absolue : `abs(reference - approximation)`.
- Erreur relative : erreur absolue divisée par `abs(reference)` uniquement si la référence est non nulle.
- Si la référence est nulle, afficher « Non définie » pour l'erreur relative.
- L'intégrale est algébrique : les parties sous l'axe des abscisses sont négatives.
- Les bornes doivent respecter `a < b` dans cette version.

Ne pas changer ces conventions sans mettre à jour le cahier des charges, les tests et la documentation.

## 7. Sécurité du parseur mathématique

L'expression saisie par l'utilisateur est une entrée non fiable.

Créer un parseur fondé sur `ast.parse` et une liste blanche explicite.

Autoriser uniquement les éléments prévus dans le cahier des charges : variable `x`, constantes autorisées, opérateurs arithmétiques simples et fonctions mathématiques approuvées.

Refuser par défaut tout nœud AST non autorisé, notamment :

- import ;
- attribut ;
- indexation ;
- lambda ;
- compréhension ;
- affectation ;
- appel arbitraire ;
- accès à des objets ou à des variables Python ;
- syntaxe non prévue.

Ne jamais utiliser `eval`, `exec`, `compile` pour exécuter directement l'entrée utilisateur, ni une méthode équivalente contournant la liste blanche.

Ajouter des limites raisonnables à la longueur de l'expression et aux puissances. Traiter explicitement les divisions par zéro, les domaines invalides, les débordements, `NaN` et les infinis.

## 8. Validation des entrées

Avant le calcul, vérifier :

- expression non vide et syntaxiquement valide ;
- fonctions et constantes autorisées ;
- `a` et `b` numériques et finis ;
- `a < b` ;
- `n` entier et compris entre 1 et 100 000 ;
- `n` pair pour Simpson ;
- au moins une méthode sélectionnée.

Ne pas commencer un calcul si les paramètres sont invalides.

Les messages visibles doivent être en français, précis et orientés vers la correction. Exemple : « La méthode de Simpson nécessite un nombre pair de subdivisions. Modifiez n puis relancez le calcul. »

## 9. Interface et design

Respecter les indications du cahier des charges :

- interface en français ;
- navigation horizontale dans exactement deux vues : « 1. Équation et paramètres » et « 2. Calcul et résultat », sans barre latérale de navigation ;
- paramètres, saisie et choix d'une méthode principale dans la première vue ; calcul, étapes, résultat et graphiques dans la deuxième ;
- comparaison des autres méthodes facultative et absente du parcours principal par défaut ;
- historique local retiré de l'interface et aucun enregistrement automatique depuis l'application ; conserver les modules et données internes existants sauf demande contraire ;
- navigation liée à l'état de session : succès vers le calcul et résultat, erreur vers la saisie ;
- zone principale claire et structurée ;
- fond général `#F5F7FB` ;
- cartes blanches `#FFFFFF` ;
- bleu principal `#2563EB` ;
- bleu foncé `#1E3A8A` ;
- texte `#172033` ;
- texte secondaire `#64748B` ;
- bordures `#E2E8F0` ;
- succès `#16A34A` ;
- avertissement `#D97706` ;
- erreur `#DC2626`.

Utiliser une grille d'espacement de 8 px, des cartes aérées et une typographie lisible. Le titre principal doit être clairement identifiable. Les contrôles de saisie doivent être regroupés dans la première vue. La deuxième vue présente le parcours complet, des étapes aux résultats et aux graphiques; le tableau comparatif, la convergence et les exports ne sont visibles que si la comparaison facultative est activée.

Ne pas ajouter de CSS global fragile ou de sélecteurs Streamlit dépendant de classes internes instables sans justification. Privilégier les composants Streamlit natifs lorsque cela permet d'obtenir une interface propre.

L'interface doit s'adapter aux écrans plus petits : empiler les colonnes, conserver les libellés et éviter les débordements.

## 10. Robustesse et gestion des erreurs

L'application ne doit pas s'arrêter brutalement à cause d'une entrée utilisateur invalide ou d'une erreur numérique prévisible.

- Encadrer les opérations susceptibles d'échouer.
- Afficher un message utilisateur compréhensible.
- Conserver le diagnostic technique dans les journaux de développement.
- Ne pas afficher de trace Python complète à l'utilisateur.
- Ne pas avaler les exceptions avec un `except` vide.
- Distinguer erreur de saisie, erreur de domaine mathématique, avertissement de référence et erreur inattendue.
- Vérifier les résultats avant affichage.
- Fermer ou libérer proprement les figures Matplotlib lorsque nécessaire.
- Limiter les données affichées pour les grands nombres de subdivisions.
- Éviter les calculs redondants et utiliser NumPy pour les tableaux de points.

Une absence absolue de bugs ne peut pas être promise. Le devoir de l'agent est de réduire les risques, de détecter les erreurs connues et de démontrer la stabilité par des tests exécutés.

## 11. Tests obligatoires

Créer `docs/PLAN_DE_TESTS.md` avant la validation finale. Ce fichier doit contenir une matrice de tests avec :

- identifiant ;
- fonctionnalité ;
- données d'entrée ;
- résultat attendu ;
- commande ou procédure ;
- résultat réellement observé ;
- statut PASS/FAIL/BLOQUÉ.

Créer `docs/JOURNAL_VALIDATION.md` et le mettre à jour après chaque lot important.

### Tests mathématiques minimum

Utiliser des cas dont l'intégrale exacte est connue :

| Fonction | Intervalle | Valeur exacte |
|---|---|---:|
| `1` | `[0, 2]` | `2` |
| `x` | `[0, 1]` | `0.5` |
| `x**2` | `[0, 1]` | `1/3` |
| `2*x + 1` | `[0, 2]` | `6` |
| `sin(x)` | `[0, pi]` | `2` |

Définir des tolérances adaptées à chaque méthode. Ne pas exiger une précision impossible d'une méthode d'ordre inférieur.

### Tests de sécurité minimum

Tester au moins :

- expression vide ;
- syntaxe invalide ;
- fonction non autorisée ;
- accès attributaire ;
- import ;
- appel interdit ;
- expression trop longue ou puissance excessive ;
- division par zéro ;
- `sqrt` hors domaine réel ;
- `log` hors domaine ;
- résultat non fini.

### Tests des paramètres minimum

Tester :

- `a >= b` ;
- borne non numérique ou non finie ;
- `n = 0` ;
- `n` négatif ;
- `n` non entier ;
- `n > 100000` ;
- `n` impair avec Simpson ;
- aucune méthode sélectionnée.

### Tests d'intégration minimum

Tester le parcours complet depuis une fonction et des paramètres valides jusqu'au tableau comparatif et aux graphiques. Tester également un parcours invalide et vérifier que l'application reste utilisable.

## 12. Commandes et environnement

Choisir une version de Python compatible avec les dépendances, de préférence Python 3.11 ou 3.12, et documenter la version réellement testée.

Prévoir des commandes claires, par exemple :

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m pytest -q
streamlit run app.py
```

Adapter les commandes pour Windows dans le README. Si le projet utilise `pyproject.toml` ou une autre configuration, documenter les commandes exactes correspondantes.

Ne pas annoncer qu'une commande a réussi si elle n'a pas été lancée dans l'environnement du projet.

## 13. Définition de « terminé »

Le projet ne peut être déclaré terminé que si :

- toutes les fonctionnalités essentielles du cahier des charges sont implémentées ;
- le moteur numérique est testé avec des cas exacts connus ;
- les tests de sécurité du parseur passent ;
- les validations des paramètres passent ;
- les erreurs absolue et relative sont vérifiées ;
- le parcours de calcul complet fonctionne ;
- les graphiques se génèrent pour les cas valides ;
- les cas invalides affichent des messages compréhensibles sans faire planter l'application ;
- l'application démarre réellement ;
- les dépendances et instructions sont documentées ;
- les tests finaux ont été exécutés après la dernière modification ;
- `docs/JOURNAL_VALIDATION.md` reflète fidèlement les résultats.

Si un critère essentiel échoue, le projet n'est pas terminé. Corriger le problème et relancer les tests concernés, puis la suite complète.

## 14. Compte rendu final obligatoire

À la fin, fournir un bilan concis et factuel contenant :

1. les fonctionnalités réalisées ;
2. les fonctionnalités non réalisées ;
3. l'architecture et les fichiers principaux créés ;
4. la version de Python et les dépendances utilisées ;
5. les commandes réellement exécutées ;
6. le nombre de tests réussis et échoués ;
7. les tests bloqués et leur raison ;
8. les problèmes connus et les limites restantes ;
9. la commande exacte pour lancer l'application.

Ne jamais utiliser « tout fonctionne parfaitement », « zéro erreur » ou « projet terminé » si les critères correspondants n'ont pas été vérifiés.

**Règle finale : la qualité et la vérification réelle priment sur la vitesse de génération du code.**
