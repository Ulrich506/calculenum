# Cahier des charges — IntegraNum

**Version :** 1.0  
**Type de projet :** Application web pédagogique de calcul numérique  
**Langue de l'interface :** Français  
**Technologies principales :** Python, Streamlit, NumPy, SciPy, Matplotlib  
**Statut :** Document de référence du projet

---

## 1. Présentation du projet

### 1.1 Contexte

Le calcul des intégrales définies est une opération importante en mathématiques, en sciences et en informatique. Certaines intégrales ne possèdent pas de primitive élémentaire facilement exploitable. Il est alors nécessaire d'utiliser des méthodes numériques pour obtenir une approximation de leur valeur.

Les méthodes numériques ne donnent pas toutes la même précision pour un même nombre de subdivisions. IntegraNum met d'abord l'accent sur le calcul d'une intégrale et ses étapes; l'utilisateur peut facultativement comparer les méthodes, mesurer leurs erreurs et visualiser leurs approximations.

### 1.2 Présentation d'IntegraNum

**IntegraNum** est une application web pédagogique qui permet de calculer et de visualiser une intégrale définie sur un intervalle borné à l'aide de plusieurs méthodes numériques.

L'application doit notamment permettre de :

- saisir une fonction réelle d'une variable ;
- définir les bornes de l'intervalle et le nombre de subdivisions ;
- appliquer différentes méthodes numériques ;
- comparer facultativement les approximations obtenues ;
- calculer les erreurs par rapport à une valeur de référence ;
- afficher des graphiques de la fonction et des approximations ;
- observer l'évolution de l'erreur lorsque le nombre de subdivisions augmente.

L'application est destinée principalement à l'apprentissage et à l'explication du calcul d'intégrales définies. La comparaison des méthodes est une option complémentaire.

### 1.3 Problématique

Comment développer une application web simple et pédagogique permettant de calculer une intégrale définie étape par étape et de visualiser le calcul, tout en offrant en option la comparaison des méthodes numériques ?

### 1.4 Objectifs

#### Objectif général

Concevoir et développer une application web fiable et ergonomique de calcul et de visualisation d'intégrales définies par différentes méthodes numériques.

#### Objectifs spécifiques

1. Implémenter correctement les méthodes numériques retenues.
2. Permettre la saisie sécurisée d'une fonction mathématique.
3. Valider les paramètres de calcul avant toute exécution.
4. Fournir une valeur de référence à l'aide de SciPy.
5. Calculer les erreurs absolue et relative.
6. Présenter les résultats dans un tableau comparatif.
7. Visualiser la fonction et les approximations.
8. Étudier la convergence des méthodes selon le nombre de subdivisions.
9. Tester les composants mathématiques et les principaux parcours de l'application.

---

## 2. Périmètre fonctionnel

### 2.1 Éléments inclus

Le domaine couvert est celui des intégrales définies de fonctions réelles d'une variable sur un intervalle borné `[a, b]`.

L'application comprend :

- les méthodes des rectangles à gauche, à droite et au point milieu ;
- la méthode composite des trapèzes ;
- la méthode composite de Simpson ;
- le calcul d'une valeur de référence avec `scipy.integrate.quad` ;
- le calcul des erreurs ;
- la comparaison facultative des méthodes ;
- les graphiques ;
- l'étude de convergence ;
- des exemples prédéfinis ;
- l'affichage facultatif des étapes intermédiaires.

### 2.2 Éléments exclus

La première version ne doit pas inclure :

- les intégrales impropres ;
- les intégrales multiples ;
- le calcul symbolique de primitives ;
- la gestion de comptes utilisateurs ;
- les rôles et permissions ;
- une administration complexe ;
- un déploiement de production ou une architecture distribuée ;
- des fonctionnalités sans rapport direct avec l'objectif pédagogique.

La comparaison, l'étude de convergence et les exports CSV/PNG sont facultatifs et restent hors du parcours principal par défaut. L'historique local n'est pas proposé dans l'interface; les modules et données SQLite existants ne sont pas supprimés.

---

## 3. Utilisateurs et scénarios d'utilisation

L'application est destinée à un utilisateur qui souhaite étudier une intégrale définie.

### Scénario principal

1. L'utilisateur ouvre IntegraNum.
2. Il choisit une fonction prédéfinie ou saisit une expression.
3. Il indique les bornes `a` et `b`.
4. Il saisit le nombre de subdivisions `n`.
5. Il choisit une méthode principale et peut activer la comparaison facultative.
6. Il lance le calcul.
7. L'application valide les entrées.
8. L'application calcule les approximations et la valeur de référence.
9. L'application affiche les résultats, les erreurs et les graphiques.
10. L'utilisateur peut modifier les paramètres et relancer le calcul.

### Scénarios d'erreur

L'application doit gérer proprement :

- une expression vide ou incorrecte ;
- une fonction contenant une opération interdite ;
- une borne non numérique ou non finie ;
- une borne telle que `a >= b` ;
- un nombre de subdivisions nul, négatif, non entier ou trop grand ;
- un nombre impair de subdivisions pour Simpson ;
- une division par zéro ou un point hors du domaine de définition ;
- un résultat numérique non fini ;
- un échec ou un avertissement du calcul de référence ;
- une erreur de génération de graphique.

Aucune de ces situations ne doit provoquer l'arrêt brutal de l'application.

---

## 4. Exigences fonctionnelles

| Identifiant | Fonctionnalité | Description | Priorité |
|---|---|---|---|
| F01 | Choix de fonction | Choisir un exemple prédéfini ou saisir une expression mathématique. | Essentielle |
| F02 | Paramètres | Saisir les bornes `a`, `b` et le nombre de subdivisions `n`. | Essentielle |
| F03 | Rectangles à gauche | Calculer l'approximation par les points gauches. | Essentielle |
| F04 | Rectangles à droite | Calculer l'approximation par les points droits. | Essentielle |
| F05 | Rectangles au milieu | Calculer l'approximation par les points milieux. | Essentielle |
| F06 | Trapèzes | Calculer l'approximation par la méthode composite des trapèzes. | Essentielle |
| F07 | Simpson | Calculer l'approximation par la méthode composite de Simpson. | Essentielle |
| F08 | Référence | Calculer une valeur de référence avec `scipy.integrate.quad`. | Essentielle |
| F09 | Erreurs | Calculer les erreurs absolue et relative. | Essentielle |
| F10 | Comparaison | Présenter facultativement les résultats des autres méthodes dans un tableau comparatif. | Facultative |
| F11 | Graphique de fonction | Tracer la fonction sur l'intervalle étudié. | Essentielle |
| F12 | Graphique d'approximation | Représenter les rectangles, trapèzes et éléments de Simpson de manière lisible. | Essentielle |
| F13 | Convergence | Montrer l'évolution de l'erreur en fonction de `n`. | Importante |
| F14 | Étapes | Afficher les valeurs intermédiaires utiles au suivi du calcul. | Importante |
| F15 | Exemples | Proposer plusieurs fonctions et intervalles de démonstration. | Importante |
| F16 | Historique | Aucun historique de calcul n'est présenté ni alimenté par l'interface. Les composants internes existants sont conservés. | Facultative |
| F17 | Export | Exporter les résultats en CSV et les graphiques en PNG. | Facultative |

### 4.1 Expressions mathématiques acceptées

L'utilisateur peut saisir des expressions utilisant la variable `x`.

Exemples :

- `x**2`
- `x**2 + 2*x + 1`
- `sin(x)`
- `cos(x)`
- `exp(-x**2)`
- `sqrt(x)`
- `log(x)`
- `1/(1+x**2)`

La syntaxe est brièvement expliquée dans l'interface. L'opérateur `**` est accepté, ainsi que `^` comme notation de saisie normalisée avant l'analyse AST. `ln` est accepté comme alias de `log`. La multiplication doit être explicite : `2*x`, et non `2x`. Ces tolérances ne changent pas la liste blanche du parseur.

### 4.2 Fonctions et constantes autorisées

La liste initiale peut comprendre :

- fonctions : `sin`, `cos`, `tan`, `exp`, `log`, `sqrt`, `abs` ;
- constantes : `pi`, `e` ;
- variable : `x` ;
- opérateurs : addition, soustraction, multiplication, division, puissance, modulo et signes unaire positif/négatif.

Toute extension de cette liste doit être testée et documentée.

---

## 5. Spécifications mathématiques

Soit une fonction `f` intégrable sur `[a, b]`, avec `a < b`, et un nombre de subdivisions entier `n >= 1`.

Le pas est :

`h = (b - a) / n`

Les points de subdivision sont :

`x_i = a + i*h`, pour `i = 0, 1, ..., n`.

### 5.1 Rectangles à gauche

`I_gauche = h * somme(f(x_i))`, pour `i = 0` à `n-1`.

### 5.2 Rectangles à droite

`I_droite = h * somme(f(x_i))`, pour `i = 1` à `n`.

### 5.3 Rectangles au point milieu

`I_milieu = h * somme(f(x_i + h/2))`, pour `i = 0` à `n-1`.

### 5.4 Méthode composite des trapèzes

`I_trapezes = h/2 * [f(x_0) + 2*somme(f(x_i), i=1 à n-1) + f(x_n)]`.

### 5.5 Méthode composite de Simpson

La méthode composite de Simpson exige un nombre pair de subdivisions.

`I_Simpson = h/3 * [f(x_0) + 4*somme(f(x_i), i impair) + 2*somme(f(x_i), i pair intérieur) + f(x_n)]`.

Si `n` est impair, l'application doit refuser ce calcul et afficher un message explicite. Elle ne doit pas modifier silencieusement `n`.

### 5.6 Valeur de référence

La référence est calculée à l'aide de `scipy.integrate.quad`.

Cette valeur est une **approximation numérique de référence**, et non une valeur mathématique exacte garantie. L'interface et le rapport doivent employer l'expression « valeur de référence ».

Pour les tests, utiliser aussi des intégrales dont la valeur exacte est connue afin de vérifier indépendamment les algorithmes.

### 5.7 Erreurs

Erreur absolue :

`E_abs = abs(I_ref - I_approx)`

Erreur relative :

`E_rel = E_abs / abs(I_ref)`, si `I_ref != 0`.

Si la valeur de référence est nulle ou suffisamment proche de zéro selon une tolérance documentée, afficher « Non définie » pour l'erreur relative. Ne pas provoquer de division par zéro.

### 5.8 Convergence

Pour comparer les méthodes, utiliser une suite de subdivisions croissantes, par exemple :

`n = 2, 4, 8, 16, 32, 64, 128, ...`

Cette suite conserve un nombre pair de subdivisions pour Simpson.

Le graphique de convergence doit représenter l'erreur en fonction de `n`. Si une erreur est nulle, ne pas tenter de placer zéro directement sur une échelle logarithmique : masquer le point concerné, utiliser une valeur plancher clairement documentée ou choisir une représentation adaptée.

### 5.9 Aire algébrique

L'intégrale définie représente une aire algébrique : les zones sous l'axe des abscisses contribuent négativement. Si la fonction change de signe, l'application doit conserver cette convention et ne pas présenter le résultat comme une aire géométrique toujours positive.

---

## 6. Sécurité et validation des expressions

### 6.1 Interdiction d'eval

L'utilisation de `eval()` et `exec()` pour interpréter l'expression saisie par l'utilisateur est strictement interdite.

Le projet doit utiliser un analyseur basé sur `ast` avec une liste blanche explicite des éléments autorisés.

### 6.2 Syntaxe interdite

Refuser notamment :

- les imports ;
- les accès aux attributs ;
- les accès par indice ;
- les compréhensions ;
- les fonctions anonymes ;
- les affectations ;
- les appels à des fonctions non autorisées ;
- toute construction Python qui ne figure pas dans la liste blanche.

Limiter la longueur de l'expression et les puissances excessives afin d'éviter les calculs déraisonnables.

### 6.3 Évaluation numérique

Le moteur doit accepter les valeurs scalaires et les tableaux NumPy lorsque cela est nécessaire.

Il doit détecter et traiter :

- les divisions par zéro ;
- les racines de nombres négatifs dans le domaine réel ;
- les logarithmes de valeurs non positives ;
- les débordements numériques ;
- les valeurs `NaN` et infinies ;
- les erreurs de forme ou de type.

Les erreurs doivent être converties en messages compréhensibles pour l'utilisateur.

---

## 7. Exigences de conception de l'interface

### 7.1 Principes généraux

L'interface doit être :

- entièrement en français ;
- sobre, moderne et pédagogique ;
- cohérente sur toutes les pages et tous les composants ;
- lisible sur ordinateur, tablette et téléphone ;
- conçue pour mettre les paramètres, les résultats et les graphiques en évidence ;
- dépourvue d'éléments décoratifs qui gênent le calcul.

L'application utilise Streamlit. Les dimensions ci-dessous sont des objectifs de mise en page ; l'agent doit les adapter aux possibilités réelles de Streamlit sans créer de CSS fragile.

### 7.2 Palette de couleurs

| Usage | Couleur |
|---|---|
| Couleur principale | `#2563EB` |
| Couleur principale foncée | `#1E3A8A` |
| Arrière-plan général | `#F5F7FB` |
| Fond des cartes | `#FFFFFF` |
| Texte principal | `#172033` |
| Texte secondaire | `#64748B` |
| Bordures | `#E2E8F0` |
| Succès | `#16A34A` |
| Avertissement | `#D97706` |
| Erreur | `#DC2626` |
| Information | `#0EA5E9` |

Les couleurs des courbes doivent être distinctes et constantes d'un graphique à l'autre. Ne pas utiliser la couleur seule pour transmettre une information : ajouter des libellés ou des styles de ligne.

### 7.3 Typographie et espacements

- Police : sans-serif système.
- Titre principal : environ 30 à 32 px.
- Titres de section : environ 20 à 24 px.
- Texte courant : environ 14 à 16 px.
- Texte secondaire : environ 12 à 13 px.
- Espacement de référence : grille de 8 px.
- Espacement entre sections : environ 24 px.
- Espacement entre cartes : environ 12 à 16 px.
- Marges intérieures des cartes : environ 16 à 20 px.
- Coins des cartes : environ 10 à 12 px.
- Bordures fines et ombres discrètes, si elles restent compatibles avec Streamlit.

### 7.4 Structure de la page principale

#### En-tête

En haut de la zone principale :

- nom « IntegraNum » ;
- sous-titre « Calcul et visualisation d'intégrales définies » ;
- courte phrase expliquant l'objectif de l'application.

Le titre doit être visible sans occuper une hauteur excessive.

#### Navigation et vue 1 — équation et paramètres

La navigation principale est horizontale et comporte exactement deux vues : « 1. Équation et paramètres » et « 2. Calcul et résultat ». Elle est liée à l'état de session. Un calcul réussi ouvre la deuxième vue; une erreur ramène à la saisie. Aucune barre latérale de navigation ou de paramètres n'est utilisée.

La première vue regroupe les paramètres dans une zone compacte, sans `st.form` et sans barre latérale dédiée :

1. titre « Paramètres du calcul » ;
2. choix d'un exemple prédéfini ;
3. champ d'expression de `f(x)` ;
4. indication de la syntaxe et des fonctions autorisées ;
5. champ numérique de la borne `a` ;
6. champ numérique de la borne `b` ;
7. champ entier `n` ;
8. choix d'une méthode principale, Simpson par défaut ;
9. case facultative « Comparer avec les autres méthodes », décochée par défaut ;
10. bouton principal « Calculer » ;
11. aperçu en direct de l'intégrale en LaTeX et aide à la saisie.

Les champs doivent avoir des libellés explicites, des valeurs initiales raisonnables et des messages d'aide courts.

#### Vue 2 — calcul et résultat

Présenter dans l'ordre l'équation, l'intégrale et ses bornes, le pas, les points réellement évalués, la formule et les substitutions de la méthode principale, son résultat et sa précision, puis la courbe de la fonction et le graphique de l'approximation. Les étapes restent cohérentes avec le moteur et limitées pour les grands `n`.

Avant tout calcul, afficher un état clair « Aucun calcul pour le moment » avec un bouton ramenant à la première vue.

La comparaison facultative n'apparaît qu'après activation de la case de la première vue. Elle regroupe dans une zone repliable le tableau comparatif, l'étude de convergence et les exports CSV/PNG. Sans activation, aucun de ces éléments ne doit encombrer le parcours principal.

#### Tableau comparatif facultatif

Colonnes minimales :

- méthode ;
- approximation ;
- erreur absolue ;
- erreur relative ;
- statut.

Les nombres doivent être formatés avec une précision lisible, sans supprimer les valeurs internes utilisées pour les calculs.

#### Graphiques

Prévoir :

1. un graphique de la fonction sur `[a,b]` ;
2. une représentation de l'approximation de la méthode sélectionnée ;
3. un graphique de convergence lorsque cette fonctionnalité est activée.

Chaque graphique doit comporter un titre, les axes nommés, une légende pertinente et une grille discrète. Les figures doivent être lisibles et ne pas être coupées dans l'interface.

#### Détails du calcul

Une zone repliable peut présenter :

- le pas `h` ;
- les points d'évaluation ;
- les valeurs de fonction correspondantes ;
- les sommes intermédiaires ;
- la formule utilisée.

Éviter d'afficher des dizaines de milliers de lignes. Limiter ou paginer les détails pour les grands `n`.

### 7.5 Adaptation aux écrans

- Grand écran : deux vues accessibles par la navigation horizontale; chaque vue utilise la largeur disponible.
- Écran moyen : conserver une hiérarchie claire et réduire les colonnes si nécessaire.
- Téléphone : empiler les éléments en une seule colonne ; les tableaux doivent rester consultables sans débordement horizontal incontrôlé.
- Les boutons principaux doivent être facilement identifiables et suffisamment grands pour être utilisés au tactile.

### 7.6 États visuels

Prévoir des états cohérents :

- chargement pendant un calcul long ;
- succès après un calcul terminé ;
- avertissement pour une limite ou une précision insuffisante ;
- erreur de validation avant le calcul ;
- erreur de calcul sans arrêt de l'application ;
- état initial avant tout calcul.

---

## 8. Architecture technique

### 8.1 Technologies

| Technologie | Rôle |
|---|---|
| Python 3.11 ou 3.12 | Langage principal |
| Streamlit | Interface web |
| NumPy | Calcul vectorisé |
| SciPy | Calcul de référence avec `integrate.quad` |
| Matplotlib | Graphiques |
| pytest | Tests automatisés |
| SQLite | Historique facultatif |
| Git | Gestion des versions |

La version exacte de Python et les versions des dépendances doivent être documentées et compatibles entre elles. Ne pas supposer qu'une version très récente de Python est compatible avec toutes les bibliothèques.

### 8.2 Structure de fichiers recommandée

```text
integranum/
├── AGENTS.md
├── README.md
├── requirements.txt
├── .gitignore
├── app.py
├── pyproject.toml                 # si utilisé pour la configuration des tests
├── src/
│   └── integranum/
│       ├── __init__.py
│       ├── fonctions.py            # analyse et évaluation sécurisée
│       ├── validation.py           # validation des paramètres
│       ├── methodes.py             # méthodes d'intégration
│       ├── erreurs.py              # erreurs absolue et relative
│       ├── reference.py            # intégration de référence SciPy
│       ├── graphiques.py            # génération des figures
│       └── historique.py           # facultatif
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── test_fonctions.py
│   │   ├── test_validation.py
│   │   ├── test_methodes.py
│   │   └── test_erreurs.py
│   └── integration/
│       └── test_calcul_complet.py
└── docs/
    ├── CAHIER_DES_CHARGES.md
    ├── PLAN_DE_DEVELOPPEMENT.md
    ├── PLAN_DE_TESTS.md
    ├── JOURNAL_VALIDATION.md
    └── GUIDE_UTILISATEUR.md
```

Cette structure peut être adaptée si l'agent justifie une meilleure organisation. Il doit toutefois conserver une séparation claire entre interface, validation, calcul, référence, erreurs et visualisation.

### 8.3 Responsabilités des modules

- `app.py` : interface Streamlit et orchestration des actions utilisateur.
- `fonctions.py` : analyse syntaxique sécurisée et évaluation des expressions.
- `validation.py` : validation des bornes, de `n` et des choix de méthodes.
- `methodes.py` : formules numériques, sans dépendance à l'interface.
- `erreurs.py` : calcul des erreurs absolue et relative.
- `reference.py` : appel contrôlé à SciPy et traitement des avertissements.
- `graphiques.py` : génération des figures Matplotlib.
- `historique.py` : persistance facultative des calculs.

Les fonctions mathématiques doivent pouvoir être testées sans lancer Streamlit.

---

## 9. Performance et robustesse

1. Utiliser NumPy pour vectoriser les évaluations lorsque cela est pertinent.
2. Autoriser `n` jusqu'à 100 000 pour les méthodes essentielles, sous réserve des limites mémoire et du temps mesuré.
3. Éviter les boucles Python inutiles sur de grands tableaux.
4. Ne pas recalculer plusieurs fois la même fonction aux mêmes points sans raison.
5. Mettre en cache uniquement les résultats dont les paramètres sont identiques et dont la mise en cache est sûre.
6. Définir une limite explicite pour les subdivisions de convergence.
7. Limiter le nombre de points affichés dans les graphiques et les détails.
8. Intercepter les exceptions aux frontières de l'interface.
9. Ne jamais masquer silencieusement une erreur.
10. Ne jamais afficher une trace technique complète à l'utilisateur final.
11. Conserver des informations de diagnostic utiles dans la console ou les journaux de développement.
12. Vérifier les résultats avant de les afficher : valeurs finies, formes cohérentes et statut valide.

L'objectif est une application qui échoue proprement lorsqu'une entrée est invalide, sans planter ni perdre toute l'interface. Aucun développement ne peut garantir mathématiquement l'absence absolue de bugs ; la robustesse doit être démontrée par les tests et les vérifications.

---

## 10. Exigences de tests

### 10.1 Tests mathématiques

Tester les méthodes sur des intégrales de valeur exacte connue, par exemple :

- `f(x) = 1` sur `[0, 2]`, intégrale exacte `2` ;
- `f(x) = x` sur `[0, 1]`, intégrale exacte `1/2` ;
- `f(x) = x**2` sur `[0, 1]`, intégrale exacte `1/3` ;
- `f(x) = 2*x + 1` sur `[0, 2]`, intégrale exacte `6` ;
- `f(x) = sin(x)` sur `[0, pi]`, intégrale exacte `2`.

Ne pas supposer que toutes les méthodes donnent exactement la même précision avec le même `n`.

### 10.2 Tests de validation et de sécurité

Vérifier :

- expression valide ;
- expression vide ;
- fonction inconnue ;
- attribut Python interdit ;
- import interdit ;
- appel interdit ;
- syntaxe invalide ;
- division par zéro ;
- domaine de `sqrt` ;
- domaine de `log` ;
- bornes invalides ;
- `n` invalide ;
- `n` impair pour Simpson ;
- référence nulle et erreur relative non définie.

### 10.3 Tests d'intégration

Vérifier le parcours complet :

1. saisie d'une fonction ;
2. validation des paramètres ;
3. exécution des méthodes ;
4. calcul de référence ;
5. calcul des erreurs ;
6. construction du tableau ;
7. génération des graphiques ;
8. affichage d'un message clair en cas d'échec.

### 10.4 Tests d'interface

Vérifier au minimum :

- démarrage de Streamlit ;
- absence d'erreur d'import ;
- chargement de la page ;
- présence des contrôles principaux ;
- calcul d'un exemple valide ;
- affichage d'une erreur de saisie sans arrêt de l'application.

---

## 11. Critères d'acceptation

Le projet est considéré comme livrable lorsque :

- [ ] l'application démarre selon les instructions du README ;
- [ ] l'utilisateur peut choisir un exemple ou saisir une expression autorisée ;
- [ ] les bornes et `n` sont validés ;
- [ ] les cinq méthodes demandées fonctionnent ;
- [ ] Simpson refuse un `n` impair avec un message explicite ;
- [ ] la valeur de référence est calculée et correctement présentée ;
- [ ] les erreurs absolue et relative sont correctes ;
- [ ] le cas d'une référence nulle est traité ;
- [ ] le tableau comparatif est cohérent ;
- [ ] les graphiques sont générés sans faire planter l'application ;
- [ ] les fonctions invalides ou dangereuses sont rejetées ;
- [ ] les tests unitaires et d'intégration critiques passent ;
- [ ] les principales erreurs sont traitées proprement ;
- [ ] les instructions d'installation et d'utilisation sont à jour ;
- [ ] le journal de validation indique les commandes réellement exécutées et leurs résultats ;
- [ ] aucun résultat de test n'est inventé ou déclaré réussi sans exécution réelle.

---

## 12. Livrables attendus

1. Code source complet et organisé.
2. Fichier `AGENTS.md` contenant les règles de travail de l'agent de développement.
3. Fichier `README.md` avec installation, lancement et utilisation.
4. Fichier `requirements.txt` ou configuration équivalente.
5. Tests automatisés.
6. `docs/PLAN_DE_TESTS.md`.
7. `docs/JOURNAL_VALIDATION.md`.
8. `docs/GUIDE_UTILISATEUR.md`.
9. Captures d'écran facultatives des principales interfaces.
10. Bilan final des fonctionnalités réalisées, non réalisées et des limites connues.

---

## 13. Ordre de réalisation conseillé

### Lot 1 — Fondations

- créer la structure du projet ;
- préparer l'environnement et les dépendances ;
- écrire le parseur sécurisé ;
- écrire les validations ;
- tester les expressions et les entrées.

### Lot 2 — Moteur numérique

- implémenter les cinq méthodes ;
- implémenter la référence SciPy ;
- calculer les erreurs ;
- tester les résultats avec des valeurs exactes connues.

### Lot 3 — Interface principale

- créer la page Streamlit ;
- construire la navigation horizontale en deux vues : « 1. Équation et paramètres » et « 2. Calcul et résultat » ;
- intégrer les formulaires ;
- présenter le parcours de calcul principal dans la deuxième vue ; le tableau comparatif et la convergence sont facultatifs.

### Lot 4 — Visualisation

- tracer la fonction ;
- tracer les approximations ;
- gérer les fonctions qui changent de signe ;
- ajouter la convergence.

### Lot 5 — Finitions

- ajouter les exemples ;
- ajouter les étapes intermédiaires ;
- éventuellement ajouter l'historique et les exports ;
- rédiger le guide utilisateur ;
- exécuter toute la suite de tests ;
- corriger et retester jusqu'à satisfaction des critères d'acceptation.

---

## 14. Décisions scientifiques et techniques à respecter

1. Une intégrale définie est une aire algébrique, pas toujours une aire géométrique positive.
2. `scipy.integrate.quad` fournit une référence numérique, pas une preuve de valeur exacte.
3. L'erreur relative n'est pas définie lorsque la référence vaut zéro.
4. Simpson composite exige un nombre pair de subdivisions.
5. L'expression utilisateur doit être analysée par liste blanche AST ; `eval` et `exec` sont interdits.
6. Les erreurs de domaine et les valeurs non finies doivent être détectées.
7. Les calculs doivent rester séparés de l'interface pour être testables.
8. Les fonctionnalités facultatives ne doivent jamais retarder ou fragiliser les fonctions essentielles.

**Fin du cahier des charges IntegraNum.**
