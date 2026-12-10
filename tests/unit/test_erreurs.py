"""Tests unitaires des erreurs absolue/relative et de la convergence (erreurs.py)."""

import math

from integranum.erreurs import (
    calculer_erreur_absolue,
    calculer_erreur_relative,
    construire_tableau_comparatif,
    etudier_convergence,
    formater_erreur_relative,
    selectionner_meilleure_methode,
)
from integranum.fonctions import compiler_expression
from integranum.methodes import executer_methodes


class TestErreurs:
    """Vérifie le calcul des erreurs absolue et relative."""

    def test_erreur_absolue_et_relative(self) -> None:
        ref = 2.0
        approx = 1.9
        err_abs = calculer_erreur_absolue(ref, approx)
        err_rel = calculer_erreur_relative(ref, approx)
        assert math.isclose(err_abs, 0.1, abs_tol=1e-12)
        assert err_rel is not None
        assert math.isclose(err_rel, 0.05, abs_tol=1e-12)

    def test_reference_nulle_erreur_relative_non_definie(self) -> None:
        err_abs = calculer_erreur_absolue(0.0, 0.02)
        err_rel = calculer_erreur_relative(0.0, 0.02)
        assert math.isclose(err_abs, 0.02, abs_tol=1e-12)
        assert err_rel is None
        assert formater_erreur_relative(err_rel) == "Non définie"

    def test_reference_quasi_nulle_sous_seuil(self) -> None:
        err_rel = calculer_erreur_relative(1e-16, 0.01)
        assert err_rel is None
        assert formater_erreur_relative(err_rel) == "Non définie"

    def test_tableau_et_meilleure_methode(self) -> None:
        fn = compiler_expression("sin(x)")
        resultats = executer_methodes(
            fn, 0.0, math.pi, 10, ["rectangles_gauche", "trapezes", "simpson"]
        )
        lignes = construire_tableau_comparatif(resultats, reference=2.0)
        assert len(lignes) == 3
        meilleure = selectionner_meilleure_methode(lignes)
        assert meilleure is not None
        assert meilleure.cle == "simpson"


class TestConvergence:
    """Vérifie l'étude de convergence sur n = 2, 4, 8, 16, 32, 64, 128."""

    def test_convergence_diminue_erreur(self) -> None:
        fn = compiler_expression("sin(x)")
        conv = etudier_convergence(
            fn,
            0.0,
            math.pi,
            ["rectangles_gauche", "trapezes", "simpson"],
            reference=2.0,
        )
        assert conv.subdivisions == (2, 4, 8, 16, 32, 64, 128)
        assert len(conv.points) == 7

        err_trap_debut = conv.points[0].erreurs_absolues["trapezes"]
        err_trap_fin = conv.points[-1].erreurs_absolues["trapezes"]
        err_simp_fin = conv.points[-1].erreurs_absolues["simpson"]

        assert err_trap_fin < err_trap_debut
        assert err_simp_fin < err_trap_fin
