"""Tests unitaires des cinq méthodes d'intégration numérique (methodes.py)."""

import math

import pytest

from integranum.fonctions import compiler_expression
from integranum.methodes import (
    executer_methodes,
    rectangles_droite,
    rectangles_gauche,
    rectangles_milieu,
    simpson,
    trapezes,
)
from integranum.validation import ORDRE_METHODES, ErreurValidation


class TestIntegralesExactesConnues:
    """Vérifie chaque méthode sur les cas mathématiques exacts du cahier des charges."""

    def test_constante_un_sur_zero_deux(self) -> None:
        fn = compiler_expression("1")
        for methode in (rectangles_gauche, rectangles_droite, rectangles_milieu, trapezes, simpson):
            res = methode(fn, 0.0, 2.0, 10)
            assert math.isclose(res.valeur, 2.0, abs_tol=1e-12)

    def test_identite_x_sur_zero_un(self) -> None:
        fn = compiler_expression("x")
        # Milieu, trapèzes et Simpson sont exacts pour les fonctions affines
        for methode in (rectangles_milieu, trapezes, simpson):
            res = methode(fn, 0.0, 1.0, 10)
            assert math.isclose(res.valeur, 0.5, abs_tol=1e-12)

        # Rectangles gauche/droite ont une erreur O(h) = h/2 = 0.05 pour n=10
        assert math.isclose(rectangles_gauche(fn, 0.0, 1.0, 10).valeur, 0.45, abs_tol=1e-12)
        assert math.isclose(rectangles_droite(fn, 0.0, 1.0, 10).valeur, 0.55, abs_tol=1e-12)

    def test_fonction_affine_deux_x_plus_un_sur_zero_deux(self) -> None:
        fn = compiler_expression("2*x + 1")
        assert math.isclose(rectangles_milieu(fn, 0.0, 2.0, 8).valeur, 6.0, abs_tol=1e-12)
        assert math.isclose(trapezes(fn, 0.0, 2.0, 8).valeur, 6.0, abs_tol=1e-12)
        assert math.isclose(simpson(fn, 0.0, 2.0, 8).valeur, 6.0, abs_tol=1e-12)

        # Pour n=10, h=0.2 : gauche = 5.6, droite = 6.4
        assert math.isclose(rectangles_gauche(fn, 0.0, 2.0, 10).valeur, 5.6, abs_tol=1e-12)
        assert math.isclose(rectangles_droite(fn, 0.0, 2.0, 10).valeur, 6.4, abs_tol=1e-12)

    def test_carre_x2_sur_zero_un(self) -> None:
        fn = compiler_expression("x**2")
        exact = 1.0 / 3.0
        # Simpson est exact dès n=2 pour tout polynôme de degré <= 3
        assert math.isclose(simpson(fn, 0.0, 1.0, 2).valeur, exact, abs_tol=1e-14)
        assert math.isclose(trapezes(fn, 0.0, 1.0, 100).valeur, exact, abs_tol=1e-4)
        assert math.isclose(rectangles_milieu(fn, 0.0, 1.0, 100).valeur, exact, abs_tol=1e-4)
        assert math.isclose(rectangles_gauche(fn, 0.0, 1.0, 1000).valeur, exact, abs_tol=1e-3)
        assert math.isclose(rectangles_droite(fn, 0.0, 1.0, 1000).valeur, exact, abs_tol=1e-3)

    def test_sinus_sur_zero_pi(self) -> None:
        fn = compiler_expression("sin(x)")
        exact = 2.0
        assert math.isclose(simpson(fn, 0.0, math.pi, 20).valeur, exact, abs_tol=1e-5)
        assert math.isclose(trapezes(fn, 0.0, math.pi, 100).valeur, exact, abs_tol=2e-4)
        assert math.isclose(rectangles_milieu(fn, 0.0, math.pi, 100).valeur, exact, abs_tol=1e-4)
        assert math.isclose(rectangles_gauche(fn, 0.0, math.pi, 1000).valeur, exact, abs_tol=1e-5)
        assert math.isclose(rectangles_droite(fn, 0.0, math.pi, 1000).valeur, exact, abs_tol=1e-5)


class TestReglesSpecifiquesMethodes:
    """Vérifie Simpson n impair, aire algébrique, grand n et détails intermédiaires."""

    def test_simpson_refuse_n_impair(self) -> None:
        fn = compiler_expression("x**2")
        with pytest.raises(ErreurValidation, match="Simpson nécessite un nombre pair"):
            simpson(fn, 0.0, 1.0, 3)

    def test_integrale_algebrique_changement_de_signe(self) -> None:
        fn = compiler_expression("x**3 - x")
        # Fonction impaire sur [-1, 1] -> aire algébrique = 0
        res = simpson(fn, -1.0, 1.0, 10)
        assert math.isclose(res.valeur, 0.0, abs_tol=1e-12)

        # Sur [-2, 0], x < 0 donne x**3 - x <= 0? Sur [-1, 0], x**3 - x >= 0; sur [0, 1], <= 0
        res_neg = simpson(fn, 0.0, 1.0, 10)
        assert math.isclose(res_neg.valeur, -0.25, abs_tol=1e-12)

    def test_grand_nombre_subdivisions_100000(self) -> None:
        fn = compiler_expression("sin(x)")
        resultats = executer_methodes(
            fn,
            0.0,
            math.pi,
            100_000,
            ["rectangles_gauche", "rectangles_droite", "rectangles_milieu", "trapezes", "simpson"],
        )
        assert len(resultats) == 5
        assert math.isclose(resultats["simpson"].valeur, 2.0, abs_tol=1e-12)
        assert resultats["simpson"].apercu_tronque is True
        assert resultats["simpson"].points_apercu.size == 50
        assert resultats["simpson"].nb_points_total == 100_001
        assert resultats["simpson"].indices_apercu[:25].tolist() == list(range(25))
        assert resultats["simpson"].indices_apercu[-25:].tolist() == list(range(99_976, 100_001))

    def test_indices_et_points_apercus_respectent_chaque_methode(self) -> None:
        fn = compiler_expression("x**2")
        resultats = executer_methodes(fn, 0.0, 1.0, 10, [*ORDRE_METHODES])
        assert resultats["rectangles_gauche"].indices_apercu.tolist() == list(range(10))
        assert resultats["rectangles_droite"].indices_apercu.tolist() == list(range(1, 11))
        assert resultats["rectangles_milieu"].indices_apercu.tolist() == list(range(10))
        assert resultats["trapezes"].indices_apercu.tolist() == list(range(11))
        assert resultats["simpson"].indices_apercu.tolist() == list(range(11))
        assert resultats["rectangles_milieu"].points_apercu.tolist() == pytest.approx(
            [(i + 0.5) / 10 for i in range(10)]
        )

    def test_details_intermediaires_et_n_egal_un(self) -> None:
        fn = compiler_expression("2*x")
        res = trapezes(fn, 0.0, 2.0, 1)
        assert math.isclose(res.valeur, 4.0, abs_tol=1e-12)
        assert res.h == 2.0
        assert res.sommes_intermediaires["somme_interieure"] == 0.0
        assert res.apercu_tronque is False
