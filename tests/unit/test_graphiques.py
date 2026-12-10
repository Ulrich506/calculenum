"""Tests unitaires de la génération de graphiques Matplotlib (graphiques.py)."""

import math

import matplotlib.pyplot as plt
import pytest

from integranum.erreurs import etudier_convergence
from integranum.fonctions import compiler_expression
from integranum.graphiques import (
    figure_vers_png_bytes,
    tracer_approximation_rectangles,
    tracer_approximation_simpson,
    tracer_approximation_trapezes,
    tracer_convergence,
    tracer_fonction,
    tracer_toutes_approximations,
)
from integranum.validation import ErreurValidation


class TestGraphiques:
    """Vérifie la génération sans erreur et l'export PNG des figures."""

    def test_tracer_fonction_changement_de_signe(self) -> None:
        fn = compiler_expression("x**3 - x")
        fig = tracer_fonction(fn, -1.5, 1.5)
        try:
            formatter = fig.axes[0].xaxis.get_major_formatter()
            assert formatter(0.25, 0) == "0,25"
            png = figure_vers_png_bytes(fig)
            assert png.startswith(b"\x89PNG")
            assert len(png) > 1000
        finally:
            plt.close(fig)

    def test_expression_puissance_en_mathtext_dans_titre_et_legende(self) -> None:
        fn = compiler_expression("x**2")
        fig = tracer_fonction(fn, 0.0, 1.0, expression="x**2")
        try:
            ax = fig.axes[0]
            assert ax.lines[0].get_label() == r"f(x) = $x^{2}$"
            assert r"f(x) = $x^{2}$" in ax.get_title()
            assert all("**" not in texte.get_text() for texte in ax.get_legend().get_texts())
            assert len(figure_vers_png_bytes(fig)) > 1000
        finally:
            plt.close(fig)

    def test_repli_texte_si_mathtext_refuse_expression(self, monkeypatch) -> None:
        import integranum.graphiques as graphiques

        monkeypatch.setattr(graphiques, "_mathtext_valide", lambda _latex: False)
        fn = compiler_expression("x**2")
        fig = tracer_fonction(fn, 0.0, 1.0, expression="x**2")
        try:
            assert fig.axes[0].lines[0].get_label() == "f(x) = x^2"
            assert "**" not in fig.axes[0].get_title()
            assert len(figure_vers_png_bytes(fig)) > 1000
        finally:
            plt.close(fig)

    def test_tracer_approximations_toutes_methodes(self) -> None:
        fn = compiler_expression("sin(x) - 0.3")
        figs = tracer_toutes_approximations(
            fn,
            0.0,
            math.pi,
            10,
            ["rectangles_gauche", "rectangles_droite", "rectangles_milieu", "trapezes", "simpson"],
        )
        assert len(figs) == 5
        for fig in figs.values():
            try:
                etiquettes_aires = {
                    collection.get_label() for collection in fig.axes[0].collections
                }
                assert "Aire algébrique sous f(x) (+)" in etiquettes_aires
                assert "Aire algébrique sous f(x) (-)" in etiquettes_aires
                assert len(fig.axes) == 1
                assert fig.axes[0].get_xlim() == pytest.approx((0.0, math.pi))
                etiquettes_fonction = [
                    texte.get_text()
                    for texte in fig.axes[0].get_legend().get_texts()
                    if texte.get_text().startswith("f(x) = ")
                ]
                assert len(etiquettes_fonction) == 1
                assert "$" in etiquettes_fonction[0]
                assert "**" not in etiquettes_fonction[0]
                png = figure_vers_png_bytes(fig)
                assert png.startswith(b"\x89PNG")
            finally:
                plt.close(fig)

    def test_simpson_graphique_refuse_n_impair(self) -> None:
        fn = compiler_expression("x**2")
        with pytest.raises(ErreurValidation):
            tracer_approximation_simpson(fn, 0.0, 1.0, 5)

    def test_plafonnement_visuel_grand_n(self) -> None:
        fn = compiler_expression("x**2")
        fig_rect = tracer_approximation_rectangles(fn, 0.0, 1.0, 100_000, "rectangles_gauche")
        fig_trap = tracer_approximation_trapezes(fn, 0.0, 1.0, 100_000)
        fig_simp = tracer_approximation_simpson(fn, 0.0, 1.0, 100_000)
        try:
            assert len(fig_rect.axes[0].patches) == 120
            assert len(fig_trap.axes[0].patches) == 120
            assert "aperçu" in fig_simp.axes[0].get_title()
        finally:
            plt.close(fig_rect)
            plt.close(fig_trap)
            plt.close(fig_simp)

    def test_convergence_erreurs_nulles_echelle_log(self) -> None:
        # Pour f(x) = 1, toutes les erreurs sont nulles : ne doit pas planter en échelle log
        fn = compiler_expression("1")
        conv = etudier_convergence(
            fn, 0.0, 2.0, ["rectangles_gauche", "trapezes", "simpson"], reference=2.0
        )
        fig = tracer_convergence(conv, type_erreur="absolue")
        try:
            png = figure_vers_png_bytes(fig)
            assert png.startswith(b"\x89PNG")
        finally:
            plt.close(fig)

    def test_convergence_partiellement_nulle_simpson_x2(self) -> None:
        # Pour x**2, Simpson a E=0 partout tandis que trapèzes/rectangles ont E > 0
        fn = compiler_expression("x**2")
        conv = etudier_convergence(
            fn, 0.0, 1.0, ["rectangles_gauche", "trapezes", "simpson"], reference=1.0 / 3.0
        )
        fig = tracer_convergence(conv, type_erreur="absolue")
        try:
            assert fig.axes[0].get_yscale() == "log"
            png = figure_vers_png_bytes(fig)
            assert png.startswith(b"\x89PNG")
        finally:
            plt.close(fig)
