"""Tests unitaires du calcul de référence SciPy (reference.py)."""

import math

import pytest

from integranum.fonctions import compiler_expression
from integranum.reference import ErreurReference, calculer_reference


class TestCalculReference:
    """Vérifie le calcul de référence avec scipy.integrate.quad et sa gestion d'erreurs."""

    @pytest.mark.parametrize(
        ("expr", "a", "b", "attendu"),
        [
            ("1", 0.0, 2.0, 2.0),
            ("x**2", 0.0, 1.0, 1.0 / 3.0),
            ("sin(x)", 0.0, math.pi, 2.0),
            ("1/(1+x**2)", 0.0, 1.0, math.pi / 4.0),
            ("x**3 - x", -1.0, 1.0, 0.0),
        ],
    )
    def test_reference_cas_connus(self, expr: str, a: float, b: float, attendu: float) -> None:
        fn = compiler_expression(expr)
        ref = calculer_reference(fn, a, b)
        assert math.isclose(ref.valeur, attendu, abs_tol=1e-10)
        assert ref.erreur_estimee >= 0.0

    def test_reference_echoue_sur_singularite(self) -> None:
        fn = compiler_expression("1/x")
        with pytest.raises(ErreurReference):
            calculer_reference(fn, -1.0, 1.0)
