"""Tests unitaires du parseur AST sécurisé et de l'évaluation numérique (fonctions.py)."""

import math

import numpy as np
import pytest

from integranum.fonctions import (
    LONGUEUR_MAX_EXPRESSION,
    ErreurDomaineMathematique,
    ErreurExpression,
    compiler_expression,
)


class TestExpressionsValides:
    """Vérifie le parsing et l'évaluation sur scalaire et tableau NumPy."""

    @pytest.mark.parametrize(
        ("expression", "x_val", "attendu"),
        [
            ("1", 5.0, 1.0),
            ("x", 2.5, 2.5),
            ("x**2", 3.0, 9.0),
            ("x^2", 3.0, 9.0),
            ("x⁰", 2.0, 1.0),
            ("x¹", 2.0, 2.0),
            ("x²", 3.0, 9.0),
            ("(x+1)³", 2.0, 27.0),
            ("x⁴", 2.0, 16.0),
            ("x⁵", 2.0, 32.0),
            ("x⁶", 2.0, 64.0),
            ("x⁷", 2.0, 128.0),
            ("x⁸", 2.0, 256.0),
            ("x⁹", 2.0, 512.0),
            ("x¹⁰", 2.0, 1024.0),
            ("x**2 + 2*x + 1", 2.0, 9.0),
            ("sin(x)", math.pi / 2, 1.0),
            ("cos(x)", 0.0, 1.0),
            ("tan(x)", 0.0, 0.0),
            ("exp(-x**2)", 0.0, 1.0),
            ("sqrt(x)", 9.0, 3.0),
            ("log(x)", math.e, 1.0),
            ("ln(x)", math.e, 1.0),
            ("abs(x)", -4.5, 4.5),
            ("1/(1+x**2)", 1.0, 0.5),
            ("x % 3", 7.0, 1.0),
            ("+x - (-2)", 3.0, 5.0),
            ("pi * e", 0.0, math.pi * math.e),
        ],
    )
    def test_evaluation_scalaire(self, expression: str, x_val: float, attendu: float) -> None:
        fn = compiler_expression(expression)
        resultat = fn(x_val)
        assert isinstance(resultat, float)
        assert math.isclose(resultat, attendu, rel_tol=1e-12, abs_tol=1e-12)

    def test_evaluation_vectorisee_constante(self) -> None:
        fn = compiler_expression("1")
        grille = np.array([0.0, 0.5, 1.0, 2.0])
        resultat = fn(grille)
        assert isinstance(resultat, np.ndarray)
        assert resultat.shape == grille.shape
        np.testing.assert_allclose(resultat, np.ones_like(grille))

    def test_evaluation_vectorisee_composee(self) -> None:
        fn = compiler_expression("exp(-x**2) + sin(x)")
        grille = np.linspace(-1.0, 1.0, 11)
        resultat = fn(grille)
        attendu = np.exp(-(grille**2)) + np.sin(grille)
        assert isinstance(resultat, np.ndarray)
        np.testing.assert_allclose(resultat, attendu, rtol=1e-12)


class TestSecuriteAST:
    """Vérifie le rejet strict des expressions dangereuses ou invalides."""

    @pytest.mark.parametrize(
        "expression_vide",
        ["", "   ", "\n\t"],
    )
    def test_expression_vide(self, expression_vide: str) -> None:
        with pytest.raises(ErreurExpression):
            compiler_expression(expression_vide)

    @pytest.mark.parametrize(
        "syntaxe_invalide",
        ["2x", "x**", "sin(", "x + * 2", "1 + )"],
    )
    def test_syntaxe_invalide(self, syntaxe_invalide: str) -> None:
        with pytest.raises(ErreurExpression):
            compiler_expression(syntaxe_invalide)

    def test_multiplication_implicite_conserve_le_message_pedagogique(self) -> None:
        with pytest.raises(ErreurExpression, match=r"2\*x, pas 2x"):
            compiler_expression("2x")

    @pytest.mark.parametrize(
        "fonction_interdite",
        [
            "eval('x')",
            "exec('x=1')",
            "__import__('os').system('ls')",
            "open('/etc/passwd')",
            "print(x)",
            "pow(x, 2)",
            "len('abc')",
            "globals()",
            "locals()",
        ],
    )
    def test_appel_ou_fonction_interdite(self, fonction_interdite: str) -> None:
        with pytest.raises(ErreurExpression):
            compiler_expression(fonction_interdite)

    @pytest.mark.parametrize(
        "construction_interdite",
        [
            "x.__class__",
            "x.__class__.__mro__",
            "(1).__class__",
            "[x for x in [1, 2]]",
            "(lambda t: t)(x)",
            "x[0]",
            "y := 1",
            "True",
            "'texte'",
            "1j",
            "x < 2",
            "x and 1",
            "1 if x > 0 else 0",
            "sin(x, 2)",
            "sin(x=1)",
            "y + 1",
        ],
    )
    def test_constructions_python_interdites(self, construction_interdite: str) -> None:
        with pytest.raises(ErreurExpression):
            compiler_expression(construction_interdite)

    @pytest.mark.parametrize(
        "expression",
        [
            "__import__('os')^2",
            "x.__class__^2",
            "__import__('os')²",
            "x.__class__²",
            "lnx(x)",
        ],
    )
    def test_alias_de_puissance_ne_contourne_pas_la_liste_blanche(self, expression: str) -> None:
        with pytest.raises(ErreurExpression):
            compiler_expression(expression)

    def test_expression_trop_longue(self) -> None:
        expr = "x" + "+1" * LONGUEUR_MAX_EXPRESSION
        with pytest.raises(ErreurExpression):
            compiler_expression(expr)

    def test_expression_trop_profonde(self) -> None:
        expr = "sin(" * 26 + "x" + ")" * 26
        with pytest.raises(ErreurExpression):
            compiler_expression(expr)


class TestDomaineMathematique:
    """Vérifie le traitement des erreurs de domaine, débordements et NaN/Inf."""

    def test_division_par_zero(self) -> None:
        fn = compiler_expression("1/x")
        with pytest.raises(ErreurDomaineMathematique, match="Division par zéro"):
            fn(0.0)
        with pytest.raises(ErreurDomaineMathematique, match="Division par zéro"):
            fn(np.array([-1.0, 0.0, 1.0]))

    def test_sqrt_hors_domaine(self) -> None:
        fn = compiler_expression("sqrt(x)")
        with pytest.raises(ErreurDomaineMathematique, match="sqrt"):
            fn(-0.1)
        with pytest.raises(ErreurDomaineMathematique, match="sqrt"):
            fn(np.array([0.0, -1.0, 4.0]))

    def test_log_hors_domaine(self) -> None:
        fn = compiler_expression("log(x)")
        with pytest.raises(ErreurDomaineMathematique, match="log"):
            fn(0.0)
        with pytest.raises(ErreurDomaineMathematique, match="log"):
            fn(-2.0)

    def test_puissance_excessive(self) -> None:
        fn = compiler_expression("x**1000")
        with pytest.raises(ErreurDomaineMathematique, match="Puissance excessive"):
            fn(2.0)

    def test_puissance_unicode_excessive(self) -> None:
        fn = compiler_expression("x¹⁰⁰⁰")
        with pytest.raises(ErreurDomaineMathematique, match="Puissance excessive"):
            fn(2.0)

    def test_puissance_negative_sur_zero(self) -> None:
        fn = compiler_expression("x**(-2)")
        with pytest.raises(ErreurDomaineMathematique, match="Division par zéro"):
            fn(0.0)

    def test_puissance_non_entiere_sur_negatif(self) -> None:
        fn = compiler_expression("x**0.5")
        with pytest.raises(ErreurDomaineMathematique):
            fn(-2.0)

    def test_debordement_numerique(self) -> None:
        fn = compiler_expression("exp(x)")
        with pytest.raises(ErreurDomaineMathematique, match="Débordement|infini"):
            fn(1000.0)

    def test_asymptote_tan(self) -> None:
        fn = compiler_expression("tan(x)")
        with pytest.raises(ErreurDomaineMathematique, match="tan"):
            fn(math.pi / 2)
