"""Calcul des erreurs absolue et relative et étude de convergence."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

from integranum.fonctions import FonctionAnalysee
from integranum.methodes import ResultatMethode, executer_methodes
from integranum.validation import METHODES_DISPONIBLES, valider_bornes, valider_methodes

# Tolérance en dessous de laquelle la référence est considérée comme nulle
# pour éviter toute instabilité ou division par zéro dans l'erreur relative.
SEUIL_REFERENCE_NULLE = 1e-12

SUBDIVISIONS_CONVERGENCE_DEFAUT: tuple[int, ...] = (2, 4, 8, 16, 32, 64, 128)


@dataclass(frozen=True)
class LigneComparaison:
    """Ligne du tableau comparatif pour une méthode donnée."""

    cle: str
    methode: str
    approximation: float
    erreur_absolue: float
    erreur_relative: float | None
    erreur_relative_affichee: str
    statut: str


@dataclass(frozen=True)
class PointConvergence:
    """Mesures pour un nombre de subdivisions n donné lors de l'étude de convergence."""

    n: int
    h: float
    approximations: dict[str, float]
    erreurs_absolues: dict[str, float]
    erreurs_relatives: dict[str, float | None]


@dataclass(frozen=True)
class ResultatConvergence:
    """Ensemble des résultats de l'étude de convergence selon n."""

    subdivisions: tuple[int, ...]
    methodes: tuple[str, ...]
    reference: float
    points: tuple[PointConvergence, ...]


def calculer_erreur_absolue(reference: float, approximation: float) -> float:
    """Calcule l'erreur absolue E_abs = |I_ref - I_approx|."""
    return abs(float(reference) - float(approximation))


def calculer_erreur_relative(
    reference: float,
    approximation: float,
    seuil_nul: float = SEUIL_REFERENCE_NULLE,
) -> float | None:
    """Calcule l'erreur relative E_rel = E_abs / |I_ref|, ou None si la référence est nulle."""
    ref_float = float(reference)
    if abs(ref_float) <= seuil_nul:
        return None
    erreur_abs = calculer_erreur_absolue(ref_float, approximation)
    return erreur_abs / abs(ref_float)


def formater_erreur_relative(erreur_relative: float | None) -> str:
    """Formate l'erreur relative en chaîne lisible ou 'Non définie'."""
    if erreur_relative is None or not math.isfinite(erreur_relative):
        return "Non définie"
    return f"{erreur_relative:.3e} ({erreur_relative * 100:.4f} %)"


def evaluer_statut_erreur(erreur_absolue: float, erreur_relative: float | None) -> str:
    """Attribue un statut pédagogique qualitatif selon la précision obtenue."""
    critere = erreur_relative if erreur_relative is not None else erreur_absolue
    if critere <= 1e-6:
        return "Très précise"
    if critere <= 1e-3:
        return "Précise"
    if critere <= 1e-1:
        return "Acceptable"
    return "À affiner (augmenter n)"


def construire_tableau_comparatif(
    resultats_methodes: dict[str, ResultatMethode],
    reference: float,
) -> list[LigneComparaison]:
    """Construit la liste ordonnée des comparaisons par rapport à la valeur de référence."""
    lignes: list[LigneComparaison] = []
    for res in resultats_methodes.values():
        err_abs = calculer_erreur_absolue(reference, res.valeur)
        err_rel = calculer_erreur_relative(reference, res.valeur)
        lignes.append(
            LigneComparaison(
                cle=res.cle,
                methode=res.nom,
                approximation=res.valeur,
                erreur_absolue=err_abs,
                erreur_relative=err_rel,
                erreur_relative_affichee=formater_erreur_relative(err_rel),
                statut=evaluer_statut_erreur(err_abs, err_rel),
            )
        )
    return lignes


def selectionner_meilleure_methode(
    lignes: Sequence[LigneComparaison],
) -> LigneComparaison | None:
    """Retourne la ligne ayant la plus petite erreur absolue."""
    if not lignes:
        return None
    return min(lignes, key=lambda ligne: ligne.erreur_absolue)


def etudier_convergence(
    fonction: FonctionAnalysee,
    a: float,
    b: float,
    methodes_selectionnees: Sequence[str],
    reference: float,
    subdivisions: Sequence[int] = SUBDIVISIONS_CONVERGENCE_DEFAUT,
) -> ResultatConvergence:
    """Calcule l'évolution de l'approximation et de l'erreur pour n croissant."""
    a_v, b_v = valider_bornes(a, b)
    methodes = valider_methodes(methodes_selectionnees)

    liste_n = tuple(int(n) for n in subdivisions)
    points: list[PointConvergence] = []

    for n_val in liste_n:
        # Si Simpson est dans la sélection mais qu'une valeur personnalisée est impaire,
        # on ignore uniquement Simpson pour ce point ou on exige des valeurs paires.
        methodes_point = list(methodes)
        if n_val % 2 != 0 and "simpson" in methodes_point:
            methodes_point = [m for m in methodes_point if m != "simpson"]

        res_n = executer_methodes(fonction, a_v, b_v, n_val, methodes_point)
        approximations: dict[str, float] = {}
        erreurs_abs: dict[str, float] = {}
        erreurs_rel: dict[str, float | None] = {}

        for cle, res in res_n.items():
            approximations[cle] = res.valeur
            erreurs_abs[cle] = calculer_erreur_absolue(reference, res.valeur)
            erreurs_rel[cle] = calculer_erreur_relative(reference, res.valeur)

        points.append(
            PointConvergence(
                n=n_val,
                h=(b_v - a_v) / n_val,
                approximations=approximations,
                erreurs_absolues=erreurs_abs,
                erreurs_relatives=erreurs_rel,
            )
        )

    return ResultatConvergence(
        subdivisions=liste_n,
        methodes=tuple(m for m in methodes if m in METHODES_DISPONIBLES),
        reference=float(reference),
        points=tuple(points),
    )
