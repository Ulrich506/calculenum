"""Tests unitaires de la validation centralisée (validation.py)."""

import math

import pytest

from integranum.fonctions import ErreurExpression
from integranum.validation import (
    N_MAX,
    ErreurValidation,
    valider_bornes,
    valider_methodes,
    valider_parametres,
    valider_subdivisions,
)


class TestValidationBornes:
    """Vérifie le contrôle des bornes a et b."""

    def test_bornes_valides(self) -> None:
        a, b = valider_bornes(-1.5, 2.5)
        assert a == -1.5
        assert b == 2.5

    @pytest.mark.parametrize(("a", "b"), [(1.0, 1.0), (2.0, 0.0), (5, -5)])
    def test_a_superieur_ou_egal_b(self, a: float, b: float) -> None:
        with pytest.raises(ErreurValidation, match="strictement inférieure"):
            valider_bornes(a, b)

    @pytest.mark.parametrize(
        ("a", "b"),
        [
            ("abc", 1.0),
            (0.0, "xyz"),
            (None, 1.0),
            (True, 2.0),
            (float("inf"), 2.0),
            (0.0, float("inf")),
            (float("nan"), 1.0),
            (0.0, float("-inf")),
        ],
    )
    def test_bornes_non_numeriques_ou_non_finies(self, a: object, b: object) -> None:
        with pytest.raises(ErreurValidation):
            valider_bornes(a, b)


class TestValidationSubdivisions:
    """Vérifie le contrôle du nombre de subdivisions n."""

    def test_n_valide(self) -> None:
        assert valider_subdivisions(10, ["rectangles_gauche", "simpson"]) == 10
        assert valider_subdivisions(1, ["trapezes"]) == 1
        assert valider_subdivisions(N_MAX, ["simpson"]) == N_MAX

    @pytest.mark.parametrize("n_invalide", [0, -1, -10, 2.5, 4.0, "abc", "4.5", None, True, N_MAX + 1])
    def test_n_invalide(self, n_invalide: object) -> None:
        with pytest.raises(ErreurValidation):
            valider_subdivisions(n_invalide, ["trapezes"])

    def test_simpson_refuse_n_impair(self) -> None:
        with pytest.raises(ErreurValidation, match="Simpson nécessite un nombre pair"):
            valider_subdivisions(5, ["rectangles_gauche", "simpson"])

    def test_autres_methodes_acceptent_n_impair(self) -> None:
        assert valider_subdivisions(5, ["rectangles_gauche", "trapezes"]) == 5


class TestValidationMethodes:
    """Vérifie la sélection des méthodes numériques."""

    def test_aucune_methode_selectionnee(self) -> None:
        with pytest.raises(ErreurValidation, match="au moins une méthode"):
            valider_methodes([])
        with pytest.raises(ErreurValidation, match="au moins une méthode"):
            valider_methodes(None)

    def test_methode_inconnue(self) -> None:
        with pytest.raises(ErreurValidation, match="inconnue"):
            valider_methodes(["monte_carlo"])

    def test_ordre_canonique_conserve(self) -> None:
        resultat = valider_methodes(["simpson", "rectangles_gauche"])
        assert resultat == ("rectangles_gauche", "simpson")


class TestValidationComplete:
    """Vérifie la validation combinée des paramètres."""

    def test_parametres_complets_valides(self) -> None:
        params = valider_parametres(
            expression="sin(x)",
            a=0.0,
            b=math.pi,
            n=10,
            methodes_selectionnees=["trapezes", "simpson"],
        )
        assert params.expression == "sin(x)"
        assert params.a == 0.0
        assert params.b == math.pi
        assert params.n == 10
        assert params.methodes == ("trapezes", "simpson")

    def test_expression_invalide_rejetee_avant_calcul(self) -> None:
        with pytest.raises(ErreurExpression):
            valider_parametres("import os", 0.0, 1.0, 10, ["trapezes"])
