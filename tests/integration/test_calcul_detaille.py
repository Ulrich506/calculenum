"""Cohérence entre les données intermédiaires moteur et leur parcours pédagogique."""

import math

import numpy as np
import pytest

from integranum.erreurs import construire_tableau_comparatif
from integranum.methodes import executer_methodes
from integranum.reference import calculer_reference
from integranum.validation import ORDRE_METHODES, valider_parametres


@pytest.mark.parametrize(
    ("expression", "a", "b", "n", "valeur_exacte"),
    [
        ("x**2", 0.0, 1.0, 10, 1.0 / 3.0),
        ("sin(x)", 0.0, math.pi, 10, 2.0),
        ("2*x+1", 0.0, 2.0, 8, 6.0),
        ("1", 0.0, 2.0, 10, 2.0),
    ],
)
def test_etapes_detaillees_reutilisent_points_et_resultats_moteur(
    expression: str, a: float, b: float, n: int, valeur_exacte: float
) -> None:
    params = valider_parametres(expression, a, b, n, ORDRE_METHODES)
    resultats = executer_methodes(params.fonction, params.a, params.b, params.n, params.methodes)
    reference = calculer_reference(params.fonction, params.a, params.b)
    tableau = construire_tableau_comparatif(resultats, reference.valeur)

    assert math.isclose(reference.valeur, valeur_exacte, rel_tol=1e-10, abs_tol=1e-10)
    assert len(tableau) == 5
    for cle, resultat in resultats.items():
        assert np.all(np.isfinite(resultat.points_apercu))
        assert np.allclose(
            params.fonction(resultat.points_apercu), resultat.valeurs_apercu,
            rtol=1e-12, atol=1e-12,
        )
        assert resultat.indices_apercu.size == resultat.points_apercu.size
        ligne = next(element for element in tableau if element.cle == cle)
        assert ligne.approximation == resultat.valeur
        assert math.isclose(ligne.erreur_absolue, abs(reference.valeur - resultat.valeur))

