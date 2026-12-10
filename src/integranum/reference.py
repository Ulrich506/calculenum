"""Calcul de la valeur numérique de référence via scipy.integrate.quad."""

from __future__ import annotations

import math
import warnings
from dataclasses import dataclass

from scipy.integrate import IntegrationWarning, quad

from integranum.fonctions import ErreurIntegraNum, FonctionAnalysee
from integranum.validation import valider_bornes


class ErreurReference(ErreurIntegraNum):
    """Erreur levée lorsque le calcul de la valeur de référence SciPy échoue."""


@dataclass(frozen=True)
class ResultatReference:
    """Résultat du calcul de référence par quadrature adaptative SciPy."""

    valeur: float
    erreur_estimee: float
    avertissement: str | None = None


def calculer_reference(
    fonction: FonctionAnalysee,
    a: float,
    b: float,
) -> ResultatReference:
    """Calcule une valeur numérique de référence à l'aide de scipy.integrate.quad."""
    a_v, b_v = valider_bornes(a, b)

    def integrande(x: float) -> float:
        return float(fonction(x))

    avertissements_captures: list[str] = []
    try:
        with warnings.catch_warnings(record=True) as liste_warnings:
            warnings.simplefilter("always", IntegrationWarning)
            valeur, erreur_estimee = quad(
                integrande,
                a_v,
                b_v,
                epsabs=1e-10,
                epsrel=1e-10,
                limit=100,
            )
            for avert in liste_warnings:
                if issubclass(avert.category, IntegrationWarning):
                    avertissements_captures.append(str(avert.message))
    except ErreurIntegraNum as exc:
        raise ErreurReference(
            "Le calcul de la valeur de référence a échoué sur le domaine de la fonction : "
            f"{exc}"
        ) from exc
    except Exception as exc:
        raise ErreurReference(
            "Le calcul de la valeur de référence avec SciPy a échoué."
        ) from exc

    valeur_float = float(valeur)
    erreur_float = float(erreur_estimee)

    if not math.isfinite(valeur_float) or not math.isfinite(erreur_float):
        raise ErreurReference(
            "La valeur de référence calculée par SciPy n'est pas finie."
        )

    message_avertissement = None
    if avertissements_captures:
        message_avertissement = (
            "Avertissement SciPy lors du calcul de la valeur de référence : "
            "la précision de la quadrature adaptative peut être limitée sur cet intervalle."
        )

    return ResultatReference(
        valeur=valeur_float,
        erreur_estimee=erreur_float,
        avertissement=message_avertissement,
    )
