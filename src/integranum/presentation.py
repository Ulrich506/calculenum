"""Préparation de rendus pédagogiques à partir des expressions autorisées."""

from __future__ import annotations

import ast
import re

from integranum.fonctions import ErreurIntegraNum, compiler_expression, normaliser_expression

_CHIFFRES_EXPOSANT_UNICODE = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")


def expression_vers_texte_lisible(expression: str) -> str:
    """Présente les puissances en notation usuelle sans exposer la syntaxe Python."""
    avec_caret = expression.replace("**", "^")
    return re.sub(
        r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+",
        lambda correspondance: "^" + str(
            int(correspondance.group().translate(_CHIFFRES_EXPOSANT_UNICODE))
        ),
        avec_caret,
    )


class _ConvertisseurLatex(ast.NodeVisitor):
    """Convertit seulement les nœuds déjà admis par le parseur sécurisé."""

    _precedence = {ast.Add: 1, ast.Sub: 1, ast.Mult: 2, ast.Div: 2, ast.Mod: 2, ast.Pow: 4}
    _fonctions = {
        "sin": r"\sin",
        "cos": r"\cos",
        "tan": r"\tan",
        "exp": r"\exp",
        "log": r"\log",
    }

    def convertir(self, noeud: ast.AST, parent: int = 0, cote: str = "") -> tuple[str, int]:
        if isinstance(noeud, ast.Expression):
            return self.convertir(noeud.body)
        if isinstance(noeud, ast.Constant) and isinstance(noeud.value, (int, float)):
            texte = repr(noeud.value)
            if "e" in texte.lower():
                mantisse, exposant = texte.lower().split("e", maxsplit=1)
                texte = rf"{mantisse}\times 10^{{{int(exposant)}}}"
            return texte, 5
        if isinstance(noeud, ast.Name):
            if noeud.id == "pi":
                return r"\pi", 5
            if noeud.id in {"x", "e"}:
                return noeud.id, 5
            raise ValueError("Nom non pris en charge dans le rendu LaTeX.")
        if isinstance(noeud, ast.UnaryOp) and isinstance(noeud.op, (ast.UAdd, ast.USub)):
            valeur, _ = self.convertir(noeud.operand, 3, "droit")
            texte = ("+" if isinstance(noeud.op, ast.UAdd) else "-") + valeur
            return texte, 3
        if isinstance(noeud, ast.BinOp) and type(noeud.op) in self._precedence:
            prec = self._precedence[type(noeud.op)]
            if isinstance(noeud.op, ast.Div):
                gauche, _ = self.convertir(noeud.left)
                droite, _ = self.convertir(noeud.right)
                texte = rf"\frac{{{gauche}}}{{{droite}}}"
                return self._parentheser(texte, prec, parent), prec
            operateur = {
                ast.Add: "+",
                ast.Sub: "-",
                ast.Mult: r"\cdot",
                ast.Mod: r"\bmod",
                ast.Pow: "^",
            }[type(noeud.op)]
            gauche, prec_gauche = self.convertir(noeud.left, prec, "gauche")
            droite, prec_droite = self.convertir(noeud.right, prec, "droit")
            if isinstance(noeud.op, ast.Pow):
                if prec_gauche <= prec:
                    gauche = rf"\left({gauche}\right)"
                texte = rf"{gauche}^{{{droite}}}"
            else:
                if prec_gauche < prec:
                    gauche = rf"\left({gauche}\right)"
                if prec_droite < prec or (
                    prec_droite == prec and isinstance(noeud.op, (ast.Sub, ast.Div, ast.Mod))
                ):
                    droite = rf"\left({droite}\right)"
                texte = f"{gauche} {operateur} {droite}"
            return self._parentheser(texte, prec, parent), prec
        if isinstance(noeud, ast.Call) and isinstance(noeud.func, ast.Name) and len(noeud.args) == 1:
            nom = noeud.func.id
            argument, _ = self.convertir(noeud.args[0])
            if nom == "sqrt":
                texte = rf"\sqrt{{{argument}}}"
            elif nom == "abs":
                texte = rf"\left|{argument}\right|"
            elif nom in self._fonctions:
                texte = rf"{self._fonctions[nom]}\left({argument}\right)"
            else:
                raise ValueError("Fonction non prise en charge dans le rendu LaTeX.")
            return texte, 5
        raise ValueError("Syntaxe non prise en charge dans le rendu LaTeX.")

    @staticmethod
    def _parentheser(texte: str, prec: int, parent: int) -> str:
        if prec < parent:
            return rf"\left({texte}\right)"
        return texte


def expression_vers_latex(expression: str) -> str | None:
    """Retourne un rendu LaTeX fidèle pour une expression autorisée, sinon None."""
    try:
        compiler_expression(expression)
        arbre = ast.parse(normaliser_expression(expression.strip()), mode="eval")
        latex, _ = _ConvertisseurLatex().convertir(arbre)
    except (ErreurIntegraNum, SyntaxError, ValueError, TypeError):
        return None
    return latex


def fonctions_utilisees(expression: str) -> tuple[str, ...]:
    """Liste les fonctions mathématiques employées dans une expression autorisée."""
    compiler_expression(expression)
    arbre = ast.parse(normaliser_expression(expression.strip()), mode="eval")
    return tuple(
        sorted(
            {
                noeud.func.id
                for noeud in ast.walk(arbre)
                if isinstance(noeud, ast.Call) and isinstance(noeud.func, ast.Name)
            }
        )
    )
