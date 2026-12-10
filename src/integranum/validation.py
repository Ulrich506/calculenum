"""Validation centralisée des entrées et paramètres de calcul d'IntegraNum."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable

import numpy as np

from integranum.fonctions import (
    ErreurIntegraNum,
    FonctionAnalysee,
    compiler_expression,
)

N_MIN = 1
N_MAX = 100_000

METHODES_DISPONIBLES: dict[str, str] = {
    "rectangles_gauche": "Rectangles à gauche",
    "rectangles_droite": "Rectangles à droite",
    "rectangles_milieu": "Rectangles au point milieu",
    "trapezes": "Trapèzes",
    "simpson": "Simpson",
}

ORDRE_METHODES: tuple[str, ...] = tuple(METHODES_DISPONIBLES.keys())


class ErreurValidation(ErreurIntegraNum):
    """Erreur levée lorsqu'un paramètre saisi par l'utilisateur est invalide."""


@dataclass(frozen=True)
class ParametresValides:
    """Ensemble des paramètres validés avant l'exécution d'un calcul."""

    expression: str
    fonction: FonctionAnalysee
    a: float
    b: float
    n: int
    methodes: tuple[str, ...]


def valider_bornes(a: object, b: object) -> tuple[float, float]:
    """Valide les bornes d'intégration a et b et vérifie a < b."""
    for nom, valeur in (("a", a), ("b", b)):
        if isinstance(valeur, bool) or valeur is None:
            raise ErreurValidation(
                f"La borne {nom} doit être un nombre réel fini."
            )
        try:
            valeur_float = float(valeur)
        except (TypeError, ValueError) as exc:
            raise ErreurValidation(
                f"La borne {nom} doit être un nombre réel fini."
            ) from exc
        if not math.isfinite(valeur_float):
            raise ErreurValidation(
                f"La borne {nom} doit être un nombre fini (ni infini, ni NaN)."
            )

    a_float = float(a)
    b_float = float(b)

    if a_float >= b_float:
        raise ErreurValidation(
            "La borne inférieure a doit être strictement inférieure à la borne supérieure b."
        )

    return a_float, b_float


def valider_methodes(methodes_selectionnees: Iterable[str] | None) -> tuple[str, ...]:
    """Valide la sélection des méthodes numériques et conserve un ordre stable."""
    if methodes_selectionnees is None:
        raise ErreurValidation(
            "Veuillez sélectionner au moins une méthode numérique à exécuter."
        )

    if isinstance(methodes_selectionnees, str):
        selection_brute = [methodes_selectionnees]
    else:
        selection_brute = list(methodes_selectionnees)

    if not selection_brute:
        raise ErreurValidation(
            "Veuillez sélectionner au moins une méthode numérique à exécuter."
        )

    inconnues = [m for m in selection_brute if m not in METHODES_DISPONIBLES]
    if inconnues:
        raise ErreurValidation(
            f"Méthode numérique inconnue : {', '.join(map(str, inconnues))}."
        )

    selection_ordonnee = tuple(m for m in ORDRE_METHODES if m in selection_brute)
    return selection_ordonnee


def valider_subdivisions(
    n: object,
    methodes_selectionnees: Iterable[str] | None = None,
) -> int:
    """Valide le nombre de subdivisions n (entier dans [1, 100000] et pair pour Simpson)."""
    if isinstance(n, bool) or n is None:
        raise ErreurValidation(
            f"Le nombre de subdivisions n doit être un entier compris entre {N_MIN} et {N_MAX}."
        )

    if isinstance(n, (int, np.integer)):
        n_int = int(n)
    elif isinstance(n, str):
        texte = n.strip()
        try:
            n_int = int(texte)
        except ValueError as exc:
            raise ErreurValidation(
                f"Le nombre de subdivisions n doit être un entier compris entre {N_MIN} et {N_MAX}."
            ) from exc
    else:
        raise ErreurValidation(
            f"Le nombre de subdivisions n doit être un entier compris entre {N_MIN} et {N_MAX}."
        )

    if n_int < N_MIN:
        raise ErreurValidation(
            f"Le nombre de subdivisions n doit être un entier supérieur ou égal à {N_MIN}."
        )
    if n_int > N_MAX:
        raise ErreurValidation(
            f"Le nombre de subdivisions n ne peut pas dépasser {N_MAX}."
        )

    if methodes_selectionnees is not None and "simpson" in set(methodes_selectionnees):
        if n_int % 2 != 0:
            raise ErreurValidation(
                "La méthode de Simpson nécessite un nombre pair de subdivisions. "
                "Modifiez n puis relancez le calcul."
            )

    return n_int


def valider_parametres(
    expression: str,
    a: object,
    b: object,
    n: object,
    methodes_selectionnees: Iterable[str] | None,
) -> ParametresValides:
    """Valide l'ensemble des paramètres avant de lancer tout calcul."""
    fonction = compiler_expression(expression)
    a_valide, b_valide = valider_bornes(a, b)
    methodes_valides = valider_methodes(methodes_selectionnees)
    n_valide = valider_subdivisions(n, methodes_valides)

    return ParametresValides(
        expression=fonction.expression,
        fonction=fonction,
        a=a_valide,
        b=b_valide,
        n=n_valide,
        methodes=methodes_valides,
    )
