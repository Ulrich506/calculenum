"""Tests d'intégration du parcours complet de calcul d'IntegraNum."""

import math

import matplotlib.pyplot as plt
import pytest

from integranum.erreurs import (
    construire_tableau_comparatif,
    etudier_convergence,
    selectionner_meilleure_methode,
)
from integranum.fonctions import ErreurDomaineMathematique, ErreurExpression
from integranum.graphiques import (
    figure_vers_png_bytes,
    tracer_convergence,
    tracer_fonction,
    tracer_toutes_approximations,
)
from integranum.methodes import executer_methodes
from integranum.reference import calculer_reference
from integranum.validation import ErreurValidation, valider_parametres


class TestParcoursComplet:
    """Vérifie la chaîne complète validation -> calcul -> référence -> erreurs -> graphiques."""

    def test_parcours_complet_valide(self) -> None:
        params = valider_parametres(
            expression="sin(x)",
            a=0.0,
            b=math.pi,
            n=16,
            methodes_selectionnees=[
                "rectangles_gauche",
                "rectangles_droite",
                "rectangles_milieu",
                "trapezes",
                "simpson",
            ],
        )

        resultats = executer_methodes(
            params.fonction, params.a, params.b, params.n, params.methodes
        )
        ref = calculer_reference(params.fonction, params.a, params.b)
        tableau = construire_tableau_comparatif(resultats, ref.valeur)
        meilleure = selectionner_meilleure_methode(tableau)
        convergence = etudier_convergence(
            params.fonction, params.a, params.b, params.methodes, ref.valeur
        )

        fig_fn = tracer_fonction(params.fonction, params.a, params.b)
        figs_approx = tracer_toutes_approximations(
            params.fonction, params.a, params.b, params.n, params.methodes
        )
        fig_conv = tracer_convergence(convergence)

        try:
            assert math.isclose(ref.valeur, 2.0, abs_tol=1e-10)
            assert len(tableau) == 5
            assert meilleure is not None
            assert meilleure.cle == "simpson"
            # Borne théorique de Simpson pour sin(x) sur [0, pi] à n=16 : pi^5/(180*16^4) ≈ 2.6e-5
            assert math.isclose(meilleure.approximation, 2.0, abs_tol=3e-5)
            assert figure_vers_png_bytes(fig_fn).startswith(b"\x89PNG")
            assert len(figs_approx) == 5
            assert figure_vers_png_bytes(fig_conv).startswith(b"\x89PNG")
        finally:
            plt.close(fig_fn)
            for f in figs_approx.values():
                plt.close(f)
            plt.close(fig_conv)

    def test_parcours_reference_nulle_x3_moins_x(self) -> None:
        params = valider_parametres("x**3 - x", -1.0, 1.0, 10, ["trapezes", "simpson"])
        resultats = executer_methodes(
            params.fonction, params.a, params.b, params.n, params.methodes
        )
        ref = calculer_reference(params.fonction, params.a, params.b)
        tableau = construire_tableau_comparatif(resultats, ref.valeur)

        assert all(ligne.erreur_relative is None for ligne in tableau)
        assert all(ligne.erreur_relative_affichee == "Non définie" for ligne in tableau)

    def test_parcours_invalide_puis_reprise(self) -> None:
        # 1. Paramètres invalides : Simpson avec n impair
        with pytest.raises(ErreurValidation):
            valider_parametres("x**2", 0.0, 1.0, 5, ["simpson"])

        # 2. Expression dangereuse
        with pytest.raises(ErreurExpression):
            valider_parametres("__import__('os')", 0.0, 1.0, 10, ["trapezes"])

        # 3. Domaine invalide à l'exécution
        params_dom = valider_parametres("log(x)", -1.0, 2.0, 4, ["trapezes"])
        with pytest.raises(ErreurDomaineMathematique):
            executer_methodes(
                params_dom.fonction, params_dom.a, params_dom.b, params_dom.n, params_dom.methodes
            )

        # 4. Le moteur reste pleinement opérationnel juste après
        params_ok = valider_parametres("x**2", 0.0, 1.0, 4, ["simpson"])
        res_ok = executer_methodes(
            params_ok.fonction, params_ok.a, params_ok.b, params_ok.n, params_ok.methodes
        )
        assert math.isclose(res_ok["simpson"].valeur, 1.0 / 3.0, abs_tol=1e-12)
