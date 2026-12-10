# Guide utilisateur — IntegraNum

## 1. Démarrer IntegraNum

Activez l'environnement virtuel puis lancez :

```bash
streamlit run app.py
```

La navigation horizontale comprend exactement deux vues : **1. Équation et paramètres** et **2. Calcul et résultat**. Il n'y a pas de barre latérale de paramètres.

## 2. Saisir une intégrale

Dans **1. Équation et paramètres** :

1. Saisissez `f(x)` ou choisissez un exemple rapide. La saisie accepte `^` comme puissance (`x^2`) et `ln` comme alias de `log`.
2. Saisissez les bornes finies `a` et `b`, avec `a < b`, puis un entier `n` entre `1` et `100 000`.
3. Choisissez une méthode principale; Simpson est sélectionnée par défaut. Simpson exige un `n` pair et l'interface l'indique dès qu'une valeur impaire est saisie.
4. L'aperçu LaTeX de l'intégrale suit les valeurs actuelles des champs. La multiplication doit être explicite : écrivez `2*x`, et non `2x`.
5. Pour afficher les autres méthodes, cochez **Comparer avec les autres méthodes** avant de cliquer sur **Calculer**. Cette option est décochée par défaut.

Les fonctions disponibles sont `sin`, `cos`, `tan`, `exp`, `log`/`ln`, `sqrt` et `abs`; les constantes sont `pi` et `e`. L'expression est analysée par une liste blanche AST sécurisée.

## 3. Lire le calcul et son résultat

Après un calcul valide, **2. Calcul et résultat** présente un parcours en sept étapes :

1. l'expression étudiée `f(x)` en LaTeX ;
2. l'intégrale et ses bornes ;
3. les paramètres `a`, `b`, `n` et le pas `h`, formule puis substitution numérique ;
4. les points et valeurs de fonction réellement évalués par le moteur, dans un tableau compact ;
5. la formule de la méthode choisie, ses substitutions, les sommes intermédiaires et l'approximation ;
6. le résultat, la référence numérique SciPy et les erreurs absolue et relative avec leurs valeurs substituées ;
7. la courbe de `f(x)` avec son aire algébrique, puis le graphique de l'approximation choisie.

SciPy fournit une **référence numérique**, et non une valeur exacte garantie. Si cette référence est nulle ou quasi nulle, l'erreur relative s'affiche « Non définie ». Pour un grand `n`, le tableau de points est limité aux premiers et derniers indices.

Avant le premier calcul, la deuxième vue indique **Aucun calcul pour le moment** et propose un bouton de retour à la saisie. **Modifier l'équation** permet de revenir au premier onglet. Une saisie invalide annule l'affichage du résultat précédent comme s'il était courant.

## 4. Comparaison facultative et historique

Quand la case de comparaison a été activée pour le calcul, un bloc repliable en bas du parcours présente le tableau comparatif, l'étude de convergence et les exports CSV/PNG. Sans cette option, ces éléments ne sont pas affichés.

L'interface ne propose pas d'historique local et n'enregistre pas les calculs dans SQLite. Les modules et fichiers SQLite déjà présents dans le projet sont conservés.
