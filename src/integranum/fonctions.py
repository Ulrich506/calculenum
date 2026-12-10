"""Analyse AST sécurisée et évaluation vectorisée des expressions mathématiques."""

from __future__ import annotations

import ast
import math
import re
from dataclasses import dataclass
from typing import Callable, Union

import numpy as np

NombreOuTableau = Union[float, np.ndarray]

LONGUEUR_MAX_EXPRESSION = 200
PROFONDEUR_MAX_AST = 25
NOEUDS_MAX_AST = 100
EXPOSANT_MAX = 500.0

CONSTANTES_AUTORISEES: dict[str, float] = {
    "pi": math.pi,
    "e": math.e,
}

FONCTIONS_AUTORISEES: dict[str, Callable[[np.ndarray], np.ndarray]] = {
    "sin": np.sin,
    "cos": np.cos,
    "tan": np.tan,
    "exp": np.exp,
    "log": np.log,
    "sqrt": np.sqrt,
    "abs": np.abs,
}


def normaliser_expression(expression: str) -> str:
    """Normalise les puissances et l'alias ln sans élargir la grammaire AST."""
    avec_puissance = expression.replace("^", "**")
    chiffres_exposant = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
    avec_exposants_unicode = re.sub(
        r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+",
        lambda correspondance: "**" + str(int(correspondance.group().translate(chiffres_exposant))),
        avec_puissance,
    )
    return re.sub(r"\bln\b(?=\s*\()", "log", avec_exposants_unicode)

OPERATEURS_BINAIRES_AUTORISES = (
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.Pow,
    ast.Mod,
)

OPERATEURS_UNAIRES_AUTORISES = (
    ast.UAdd,
    ast.USub,
)


class ErreurIntegraNum(Exception):
    """Exception de base pour toutes les erreurs contrôlées d'IntegraNum."""


class ErreurExpression(ErreurIntegraNum):
    """Erreur levée lorsqu'une expression mathématique est invalide ou non autorisée."""


class ErreurDomaineMathematique(ErreurIntegraNum):
    """Erreur levée lors d'une violation de domaine ou d'un résultat numérique non fini."""


@dataclass(frozen=True)
class ExempleFonction:
    """Représente un exemple prédéfini de fonction et d'intervalle."""

    nom: str
    expression: str
    a: float
    b: float
    n_defaut: int
    description: str


EXEMPLES_FONCTIONS: list[ExempleFonction] = [
    ExempleFonction(
        nom="Parabole : x**2 sur [0, 1]",
        expression="x**2",
        a=0.0,
        b=1.0,
        n_defaut=10,
        description="Polynôme de degré 2 (intégrale exacte : 1/3 ≈ 0,333333).",
    ),
    ExempleFonction(
        nom="Sinus : sin(x) sur [0, pi]",
        expression="sin(x)",
        a=0.0,
        b=math.pi,
        n_defaut=10,
        description="Arche positive de sin(x) (intégrale exacte : 2).",
    ),
    ExempleFonction(
        nom="Gaussienne : exp(-x**2) sur [-1, 1]",
        expression="exp(-x**2)",
        a=-1.0,
        b=1.0,
        n_defaut=10,
        description="Fonction sans primitive élémentaire classique.",
    ),
    ExempleFonction(
        nom="Fonction rationnelle : 1/(1+x**2) sur [0, 1]",
        expression="1/(1+x**2)",
        a=0.0,
        b=1.0,
        n_defaut=10,
        description="Intégrale exacte égale à pi/4 ≈ 0,785398.",
    ),
    ExempleFonction(
        nom="Polynôme : x**2 + 2*x + 1 sur [0, 2]",
        expression="x**2 + 2*x + 1",
        a=0.0,
        b=2.0,
        n_defaut=10,
        description="Polynôme positif (intégrale exacte : 26/3 ≈ 8,666667).",
    ),
    ExempleFonction(
        nom="Changement de signe : x**3 - x sur [-1, 1]",
        expression="x**3 - x",
        a=-1.0,
        b=1.0,
        n_defaut=10,
        description="Fonction impaire sur intervalle symétrique : aire algébrique nulle.",
    ),
    ExempleFonction(
        nom="Logarithme : log(x) sur [1, 3]",
        expression="log(x)",
        a=1.0,
        b=3.0,
        n_defaut=10,
        description="Domaine strictement positif (x > 0).",
    ),
    ExempleFonction(
        nom="Racine carrée : sqrt(x) sur [0, 4]",
        expression="sqrt(x)",
        a=0.0,
        b=4.0,
        n_defaut=10,
        description="Intégrale exacte égale à 16/3 ≈ 5,333333.",
    ),
]


@dataclass(frozen=True)
class FonctionAnalysee:
    """Expression mathématique validée par AST et prête pour l'évaluation."""

    expression: str
    _evaluateur: Callable[[NombreOuTableau], NombreOuTableau]

    def __call__(self, x: Union[int, float, np.number, np.ndarray]) -> NombreOuTableau:
        """Évalue la fonction de façon sécurisée sur un scalaire ou un tableau NumPy."""
        est_tableau = isinstance(x, np.ndarray)
        if est_tableau:
            if x.size == 0:
                return np.array([], dtype=np.float64)
            entree = np.asarray(x, dtype=np.float64)
            if not np.all(np.isfinite(entree)):
                raise ErreurDomaineMathematique(
                    "Les points d'évaluation doivent tous être des nombres réels finis."
                )
        else:
            if isinstance(x, bool) or not isinstance(x, (int, float, np.number)):
                raise ErreurDomaineMathematique(
                    "La variable x doit être un nombre réel fini."
                )
            entree_scalaire = float(x)
            if not math.isfinite(entree_scalaire):
                raise ErreurDomaineMathematique(
                    "La variable x doit être un nombre réel fini."
                )
            entree = entree_scalaire

        try:
            with np.errstate(divide="raise", invalid="raise", over="raise"):
                resultat = self._evaluateur(entree)
        except ErreurIntegraNum:
            raise
        except FloatingPointError as exc:
            message = str(exc).lower()
            if "overflow" in message:
                raise ErreurDomaineMathematique(
                    "Débordement numérique détecté lors de l'évaluation de la fonction."
                ) from exc
            if "divide" in message:
                raise ErreurDomaineMathematique(
                    "Division par zéro détectée lors de l'évaluation de la fonction."
                ) from exc
            raise ErreurDomaineMathematique(
                "Valeur mathématique indéfinie détectée lors de l'évaluation de la fonction."
            ) from exc
        except OverflowError as exc:
            raise ErreurDomaineMathematique(
                "Débordement numérique détecté lors de l'évaluation de la fonction."
            ) from exc
        except ZeroDivisionError as exc:
            raise ErreurDomaineMathematique(
                "Division par zéro détectée lors de l'évaluation de la fonction."
            ) from exc
        except ValueError as exc:
            raise ErreurDomaineMathematique(
                "Domaine mathématique invalide lors de l'évaluation de la fonction."
            ) from exc

        if est_tableau:
            if np.isscalar(resultat):
                sortie = np.full(entree.shape, float(resultat), dtype=np.float64)
            else:
                sortie = np.asarray(resultat, dtype=np.float64)
                if sortie.shape != entree.shape:
                    sortie = np.broadcast_to(sortie, entree.shape).astype(np.float64)
            if np.any(np.isnan(sortie)):
                raise ErreurDomaineMathematique(
                    "Résultat indéfini (NaN) détecté lors de l'évaluation de la fonction."
                )
            if not np.all(np.isfinite(sortie)):
                raise ErreurDomaineMathematique(
                    "Résultat non fini (infini) détecté lors de l'évaluation de la fonction."
                )
            return sortie

        sortie_scalaire = float(np.asarray(resultat).item()) if isinstance(resultat, np.ndarray) else float(resultat)
        if math.isnan(sortie_scalaire):
            raise ErreurDomaineMathematique(
                "Résultat indéfini (NaN) détecté lors de l'évaluation de la fonction."
            )
        if not math.isfinite(sortie_scalaire):
            raise ErreurDomaineMathematique(
                "Résultat non fini (infini) détecté lors de l'évaluation de la fonction."
            )
        return sortie_scalaire


def _verifier_complexite_ast(racine: ast.AST) -> None:
    """Vérifie que l'arbre syntaxique reste dans des bornes raisonnables."""
    nombre_noeuds = 0
    pile: list[tuple[ast.AST, int]] = [(racine, 1)]
    while pile:
        noeud, profondeur = pile.pop()
        nombre_noeuds += 1
        if profondeur > PROFONDEUR_MAX_AST:
            raise ErreurExpression(
                "L'expression est trop imbriquée. Simplifiez les parenthèses."
            )
        if nombre_noeuds > NOEUDS_MAX_AST:
            raise ErreurExpression(
                "L'expression est trop complexe pour être évaluée en sécurité."
            )
        for enfant in ast.iter_child_nodes(noeud):
            pile.append((enfant, profondeur + 1))


def _compiler_noeud(noeud: ast.AST) -> Callable[[NombreOuTableau], NombreOuTableau]:
    """Compile récursivement un nœud AST autorisé en évaluateur sûr sans eval/exec."""
    if isinstance(noeud, ast.Expression):
        return _compiler_noeud(noeud.body)

    if isinstance(noeud, ast.Constant):
        valeur = noeud.value
        if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
            raise ErreurExpression(
                "Seules les constantes numériques réelles sont autorisées."
            )
        valeur_float = float(valeur)
        if not math.isfinite(valeur_float):
            raise ErreurExpression(
                "Constante numérique non finie détectée dans l'expression."
            )
        return lambda _x, v=valeur_float: v

    if isinstance(noeud, ast.Name):
        if not isinstance(noeud.ctx, ast.Load):
            raise ErreurExpression("Affectation ou modification de variable interdite.")
        if noeud.id == "x":
            return lambda x: x
        if noeud.id in CONSTANTES_AUTORISEES:
            constante = CONSTANTES_AUTORISEES[noeud.id]
            return lambda _x, c=constante: c
        raise ErreurExpression(
            f"Identifiant non autorisé : '{noeud.id}'. "
            "Utilisez uniquement la variable x et les constantes pi ou e."
        )

    if isinstance(noeud, ast.UnaryOp):
        if not isinstance(noeud.op, OPERATEURS_UNAIRES_AUTORISES):
            raise ErreurExpression("Opérateur unaire non autorisé.")
        operande = _compiler_noeud(noeud.operand)
        if isinstance(noeud.op, ast.UAdd):
            return lambda x, fn=operande: +fn(x)
        return lambda x, fn=operande: -fn(x)

    if isinstance(noeud, ast.BinOp):
        if not isinstance(noeud.op, OPERATEURS_BINAIRES_AUTORISES):
            raise ErreurExpression("Opérateur arithmétique non autorisé.")
        gauche = _compiler_noeud(noeud.left)
        droite = _compiler_noeud(noeud.right)

        if isinstance(noeud.op, ast.Add):
            return lambda x, g=gauche, d=droite: g(x) + d(x)
        if isinstance(noeud.op, ast.Sub):
            return lambda x, g=gauche, d=droite: g(x) - d(x)
        if isinstance(noeud.op, ast.Mult):
            return lambda x, g=gauche, d=droite: g(x) * d(x)
        if isinstance(noeud.op, ast.Div):
            def evaluer_division(x: NombreOuTableau, g=gauche, d=droite) -> NombreOuTableau:
                num = g(x)
                den = d(x)
                if np.any(np.asarray(den) == 0):
                    raise ErreurDomaineMathematique(
                        "Division par zéro détectée lors de l'évaluation de la fonction."
                    )
                return num / den

            return evaluer_division

        if isinstance(noeud.op, ast.Mod):
            def evaluer_modulo(x: NombreOuTableau, g=gauche, d=droite) -> NombreOuTableau:
                num = g(x)
                den = d(x)
                if np.any(np.asarray(den) == 0):
                    raise ErreurDomaineMathematique(
                        "Modulo par zéro détecté lors de l'évaluation de la fonction."
                    )
                return num % den

            return evaluer_modulo

        if isinstance(noeud.op, ast.Pow):
            def evaluer_puissance(x: NombreOuTableau, g=gauche, d=droite) -> NombreOuTableau:
                base = g(x)
                exposant = d(x)
                exp_arr = np.asarray(exposant, dtype=np.float64)
                base_arr = np.asarray(base, dtype=np.float64)
                if np.any(np.isnan(exp_arr)) or np.any(np.isnan(base_arr)):
                    raise ErreurDomaineMathematique(
                        "Opération indéfinie détectée dans une puissance."
                    )
                if np.any(np.abs(exp_arr) > EXPOSANT_MAX):
                    raise ErreurDomaineMathematique(
                        f"Puissance excessive détectée (exposant limité à ±{int(EXPOSANT_MAX)})."
                    )
                if np.any((base_arr == 0) & (exp_arr < 0)):
                    raise ErreurDomaineMathematique(
                        "Division par zéro détectée (0 élevé à une puissance négative)."
                    )
                if np.any((base_arr < 0) & (np.floor(exp_arr) != exp_arr)):
                    raise ErreurDomaineMathematique(
                        "Domaine réel invalide : un nombre négatif ne peut pas être élevé à un exposant non entier."
                    )
                return np.power(base, exposant)

            return evaluer_puissance

    if isinstance(noeud, ast.Call):
        if not isinstance(noeud.func, ast.Name):
            raise ErreurExpression(
                "Appel de méthode ou accès attributaire non autorisé."
            )
        nom_fonction = noeud.func.id
        if nom_fonction not in FONCTIONS_AUTORISEES:
            liste_f = ", ".join(sorted(FONCTIONS_AUTORISEES))
            raise ErreurExpression(
                f"Fonction non autorisée : '{nom_fonction}'. "
                f"Fonctions autorisées : {liste_f}."
            )
        if len(noeud.args) != 1 or len(noeud.keywords) != 0:
            raise ErreurExpression(
                f"La fonction '{nom_fonction}' attend exactement un argument positionnel."
            )
        if isinstance(noeud.args[0], ast.Starred):
            raise ErreurExpression("Syntaxe d'argument '*args' non autorisée.")

        arg_fn = _compiler_noeud(noeud.args[0])
        fn_numpy = FONCTIONS_AUTORISEES[nom_fonction]

        def evaluer_appel(
            x: NombreOuTableau,
            nom: str = nom_fonction,
            arg: Callable[[NombreOuTableau], NombreOuTableau] = arg_fn,
            op: Callable[[np.ndarray], np.ndarray] = fn_numpy,
        ) -> NombreOuTableau:
            val = arg(x)
            val_arr = np.asarray(val, dtype=np.float64)
            if nom == "sqrt" and np.any(val_arr < 0):
                raise ErreurDomaineMathematique(
                    "Domaine invalide pour sqrt : la valeur sous la racine carrée doit être >= 0."
                )
            if nom == "log" and np.any(val_arr <= 0):
                raise ErreurDomaineMathematique(
                    "Domaine invalide pour log : l'argument du logarithme doit être strictement positif (> 0)."
                )
            if nom == "tan" and np.any(np.isclose(np.cos(val_arr), 0.0, atol=1e-14)):
                raise ErreurDomaineMathematique(
                    "Domaine invalide pour tan : asymptote verticale détectée (cos(x) nul)."
                )
            return op(val)

        return evaluer_appel

    raise ErreurExpression(
        "La fonction saisie contient une opération ou syntaxe non autorisée."
    )


def compiler_expression(expression: str) -> FonctionAnalysee:
    """Analyse et valide une expression mathématique via AST (sans eval/exec)."""
    if not isinstance(expression, str):
        raise ErreurExpression("L'expression mathématique doit être une chaîne de caractères.")

    expr_originale = expression.strip()
    expr_nettoyee = normaliser_expression(expr_originale)
    if not expr_originale:
        raise ErreurExpression(
            "Veuillez saisir une expression mathématique pour f(x), par exemple x**2."
        )

    if len(expr_originale) > LONGUEUR_MAX_EXPRESSION or len(expr_nettoyee) > LONGUEUR_MAX_EXPRESSION:
        raise ErreurExpression(
            f"L'expression est trop longue ({max(len(expr_originale), len(expr_nettoyee))} caractères, "
            f"maximum {LONGUEUR_MAX_EXPRESSION})."
        )

    try:
        arbre = ast.parse(expr_nettoyee, mode="eval")
    except SyntaxError as exc:
        raise ErreurExpression(
            "Syntaxe mathématique invalide. Vérifiez les parenthèses et utilisez '*' pour "
            "les multiplications (ex. 2*x, pas 2x) et '**' ou '^' pour les puissances (ex. x**2)."
        ) from exc

    _verifier_complexite_ast(arbre)
    evaluateur = _compiler_noeud(arbre)
    return FonctionAnalysee(expression=expr_originale, _evaluateur=evaluateur)
