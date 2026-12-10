"""Implémentation vectorisée des cinq méthodes d'intégration numérique."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from integranum.fonctions import ErreurDomaineMathematique, FonctionAnalysee
from integranum.validation import (
    METHODES_DISPONIBLES,
    ErreurValidation,
    valider_bornes,
    valider_methodes,
    valider_subdivisions,
)

MAX_POINTS_APERCU = 50


@dataclass(frozen=True)
class ResultatMethode:
    """Résultat d'une méthode d'intégration et détails pédagogiques associés."""

    cle: str
    nom: str
    valeur: float
    h: float
    n: int
    formule: str
    sommes_intermediaires: dict[str, float]
    points_apercu: np.ndarray
    valeurs_apercu: np.ndarray
    indices_apercu: np.ndarray
    nb_points_total: int
    apercu_tronque: bool


def _verifier_resultat_fini(valeur: float, nom_methode: str) -> float:
    """Vérifie qu'un résultat numérique est réel et fini."""
    valeur_float = float(valeur)
    if not math.isfinite(valeur_float):
        raise ErreurDomaineMathematique(
            f"Le résultat obtenu pour {nom_methode} n'est pas un nombre fini."
        )
    return valeur_float


def _preparer_apercu(
    points: np.ndarray,
    valeurs: np.ndarray,
    indices: np.ndarray,
    limite: int = MAX_POINTS_APERCU,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, int, bool]:
    """Limite les points d'affichage en gardant leurs indices et les deux extrémités."""
    total = int(points.size)
    if total <= limite:
        return points.copy(), valeurs.copy(), indices.copy(), total, False
    debut = limite // 2
    fin = limite - debut
    selection = np.concatenate((np.arange(debut), np.arange(total - fin, total)))
    return points[selection].copy(), valeurs[selection].copy(), indices[selection].copy(), total, True


def _construire_gauche(x_noeuds: np.ndarray, y_gauche: np.ndarray, h: float, n: int) -> ResultatMethode:
    somme = float(np.sum(y_gauche))
    valeur = _verifier_resultat_fini(h * somme, METHODES_DISPONIBLES["rectangles_gauche"])
    pts, vals, idx, total, tronque = _preparer_apercu(
        x_noeuds[:-1], y_gauche, np.arange(n, dtype=np.int64)
    )
    return ResultatMethode(
        cle="rectangles_gauche",
        nom=METHODES_DISPONIBLES["rectangles_gauche"],
        valeur=valeur,
        h=h,
        n=n,
        formule="I_gauche = h * somme(f(x_i) pour i = 0 à n-1)",
        sommes_intermediaires={"somme_f_xi": somme},
        points_apercu=pts,
        valeurs_apercu=vals,
        indices_apercu=idx,
        nb_points_total=total,
        apercu_tronque=tronque,
    )


def _construire_droite(x_noeuds: np.ndarray, y_droite: np.ndarray, h: float, n: int) -> ResultatMethode:
    somme = float(np.sum(y_droite))
    valeur = _verifier_resultat_fini(h * somme, METHODES_DISPONIBLES["rectangles_droite"])
    pts, vals, idx, total, tronque = _preparer_apercu(
        x_noeuds[1:], y_droite, np.arange(1, n + 1, dtype=np.int64)
    )
    return ResultatMethode(
        cle="rectangles_droite",
        nom=METHODES_DISPONIBLES["rectangles_droite"],
        valeur=valeur,
        h=h,
        n=n,
        formule="I_droite = h * somme(f(x_i) pour i = 1 à n)",
        sommes_intermediaires={"somme_f_xi": somme},
        points_apercu=pts,
        valeurs_apercu=vals,
        indices_apercu=idx,
        nb_points_total=total,
        apercu_tronque=tronque,
    )


def _construire_milieu(x_milieux: np.ndarray, y_milieux: np.ndarray, h: float, n: int) -> ResultatMethode:
    somme = float(np.sum(y_milieux))
    valeur = _verifier_resultat_fini(h * somme, METHODES_DISPONIBLES["rectangles_milieu"])
    pts, vals, idx, total, tronque = _preparer_apercu(
        x_milieux, y_milieux, np.arange(n, dtype=np.int64)
    )
    return ResultatMethode(
        cle="rectangles_milieu",
        nom=METHODES_DISPONIBLES["rectangles_milieu"],
        valeur=valeur,
        h=h,
        n=n,
        formule="I_milieu = h * somme(f(x_i + h/2) pour i = 0 à n-1)",
        sommes_intermediaires={"somme_f_milieux": somme},
        points_apercu=pts,
        valeurs_apercu=vals,
        indices_apercu=idx,
        nb_points_total=total,
        apercu_tronque=tronque,
    )


def _construire_trapezes(x_noeuds: np.ndarray, y_noeuds: np.ndarray, h: float, n: int) -> ResultatMethode:
    f_x0 = float(y_noeuds[0])
    f_xn = float(y_noeuds[-1])
    somme_interieure = float(np.sum(y_noeuds[1:-1]))
    valeur = _verifier_resultat_fini(
        (h / 2.0) * (f_x0 + 2.0 * somme_interieure + f_xn),
        METHODES_DISPONIBLES["trapezes"],
    )
    pts, vals, idx, total, tronque = _preparer_apercu(
        x_noeuds, y_noeuds, np.arange(n + 1, dtype=np.int64)
    )
    return ResultatMethode(
        cle="trapezes",
        nom=METHODES_DISPONIBLES["trapezes"],
        valeur=valeur,
        h=h,
        n=n,
        formule="I_trapezes = (h/2) * [f(x_0) + 2 * somme(f(x_i), i=1..n-1) + f(x_n)]",
        sommes_intermediaires={
            "f(x_0)": f_x0,
            "somme_interieure": somme_interieure,
            "f(x_n)": f_xn,
        },
        points_apercu=pts,
        valeurs_apercu=vals,
        indices_apercu=idx,
        nb_points_total=total,
        apercu_tronque=tronque,
    )


def _construire_simpson(x_noeuds: np.ndarray, y_noeuds: np.ndarray, h: float, n: int) -> ResultatMethode:
    if n % 2 != 0:
        raise ErreurValidation(
            "La méthode de Simpson nécessite un nombre pair de subdivisions. "
            "Modifiez n puis relancez le calcul."
        )
    f_x0 = float(y_noeuds[0])
    f_xn = float(y_noeuds[-1])
    somme_impairs = float(np.sum(y_noeuds[1:-1:2]))
    somme_pairs_interieurs = float(np.sum(y_noeuds[2:-1:2]))
    valeur = _verifier_resultat_fini(
        (h / 3.0) * (f_x0 + 4.0 * somme_impairs + 2.0 * somme_pairs_interieurs + f_xn),
        METHODES_DISPONIBLES["simpson"],
    )
    pts, vals, idx, total, tronque = _preparer_apercu(
        x_noeuds, y_noeuds, np.arange(n + 1, dtype=np.int64)
    )
    return ResultatMethode(
        cle="simpson",
        nom=METHODES_DISPONIBLES["simpson"],
        valeur=valeur,
        h=h,
        n=n,
        formule=(
            "I_Simpson = (h/3) * [f(x_0) + 4 * somme(f(x_i), i impair) "
            "+ 2 * somme(f(x_i), i pair intérieur) + f(x_n)]"
        ),
        sommes_intermediaires={
            "f(x_0)": f_x0,
            "somme_indices_impairs": somme_impairs,
            "somme_indices_pairs_interieurs": somme_pairs_interieurs,
            "f(x_n)": f_xn,
        },
        points_apercu=pts,
        valeurs_apercu=vals,
        indices_apercu=idx,
        nb_points_total=total,
        apercu_tronque=tronque,
    )


def rectangles_gauche(fonction: FonctionAnalysee, a: float, b: float, n: int) -> ResultatMethode:
    """Calcule l'intégrale par la méthode des rectangles à gauche."""
    a_v, b_v = valider_bornes(a, b)
    n_v = valider_subdivisions(n, ("rectangles_gauche",))
    h = (b_v - a_v) / n_v
    x_noeuds = np.linspace(a_v, b_v, n_v + 1, dtype=np.float64)
    y_gauche = np.asarray(fonction(x_noeuds[:-1]), dtype=np.float64)
    return _construire_gauche(x_noeuds, y_gauche, h, n_v)


def rectangles_droite(fonction: FonctionAnalysee, a: float, b: float, n: int) -> ResultatMethode:
    """Calcule l'intégrale par la méthode des rectangles à droite."""
    a_v, b_v = valider_bornes(a, b)
    n_v = valider_subdivisions(n, ("rectangles_droite",))
    h = (b_v - a_v) / n_v
    x_noeuds = np.linspace(a_v, b_v, n_v + 1, dtype=np.float64)
    y_droite = np.asarray(fonction(x_noeuds[1:]), dtype=np.float64)
    return _construire_droite(x_noeuds, y_droite, h, n_v)


def rectangles_milieu(fonction: FonctionAnalysee, a: float, b: float, n: int) -> ResultatMethode:
    """Calcule l'intégrale par la méthode des rectangles au point milieu."""
    a_v, b_v = valider_bornes(a, b)
    n_v = valider_subdivisions(n, ("rectangles_milieu",))
    h = (b_v - a_v) / n_v
    x_noeuds = np.linspace(a_v, b_v, n_v + 1, dtype=np.float64)
    x_milieux = 0.5 * (x_noeuds[:-1] + x_noeuds[1:])
    y_milieux = np.asarray(fonction(x_milieux), dtype=np.float64)
    return _construire_milieu(x_milieux, y_milieux, h, n_v)


def trapezes(fonction: FonctionAnalysee, a: float, b: float, n: int) -> ResultatMethode:
    """Calcule l'intégrale par la méthode composite des trapèzes."""
    a_v, b_v = valider_bornes(a, b)
    n_v = valider_subdivisions(n, ("trapezes",))
    h = (b_v - a_v) / n_v
    x_noeuds = np.linspace(a_v, b_v, n_v + 1, dtype=np.float64)
    y_noeuds = np.asarray(fonction(x_noeuds), dtype=np.float64)
    return _construire_trapezes(x_noeuds, y_noeuds, h, n_v)


def simpson(fonction: FonctionAnalysee, a: float, b: float, n: int) -> ResultatMethode:
    """Calcule l'intégrale par la méthode composite de Simpson (n pair requis)."""
    a_v, b_v = valider_bornes(a, b)
    n_v = valider_subdivisions(n, ("simpson",))
    h = (b_v - a_v) / n_v
    x_noeuds = np.linspace(a_v, b_v, n_v + 1, dtype=np.float64)
    y_noeuds = np.asarray(fonction(x_noeuds), dtype=np.float64)
    return _construire_simpson(x_noeuds, y_noeuds, h, n_v)


def executer_methodes(
    fonction: FonctionAnalysee,
    a: float,
    b: float,
    n: int,
    methodes_selectionnees: Sequence[str],
) -> dict[str, ResultatMethode]:
    """Exécute les méthodes sélectionnées en évitant les évaluations redondantes."""
    a_v, b_v = valider_bornes(a, b)
    methodes = valider_methodes(methodes_selectionnees)
    n_v = valider_subdivisions(n, methodes)

    h = (b_v - a_v) / n_v
    x_noeuds = np.linspace(a_v, b_v, n_v + 1, dtype=np.float64)
    ensemble = set(methodes)

    besoin_gauche = "rectangles_gauche" in ensemble
    besoin_droite = "rectangles_droite" in ensemble
    besoin_trapezes = "trapezes" in ensemble
    besoin_simpson = "simpson" in ensemble
    besoin_milieu = "rectangles_milieu" in ensemble

    y_noeuds: np.ndarray | None = None
    y_gauche: np.ndarray | None = None
    y_droite: np.ndarray | None = None

    besoin_x0 = besoin_gauche or besoin_trapezes or besoin_simpson
    besoin_xn = besoin_droite or besoin_trapezes or besoin_simpson

    if besoin_x0 and besoin_xn:
        y_noeuds = np.asarray(fonction(x_noeuds), dtype=np.float64)
        y_gauche = y_noeuds[:-1]
        y_droite = y_noeuds[1:]
    elif besoin_gauche:
        y_gauche = np.asarray(fonction(x_noeuds[:-1]), dtype=np.float64)
    elif besoin_droite:
        y_droite = np.asarray(fonction(x_noeuds[1:]), dtype=np.float64)

    y_milieux: np.ndarray | None = None
    x_milieux: np.ndarray | None = None
    if besoin_milieu:
        x_milieux = 0.5 * (x_noeuds[:-1] + x_noeuds[1:])
        y_milieux = np.asarray(fonction(x_milieux), dtype=np.float64)

    resultats: dict[str, ResultatMethode] = {}
    for cle in methodes:
        if cle == "rectangles_gauche":
            assert y_gauche is not None
            resultats[cle] = _construire_gauche(x_noeuds, y_gauche, h, n_v)
        elif cle == "rectangles_droite":
            assert y_droite is not None
            resultats[cle] = _construire_droite(x_noeuds, y_droite, h, n_v)
        elif cle == "rectangles_milieu":
            assert x_milieux is not None and y_milieux is not None
            resultats[cle] = _construire_milieu(x_milieux, y_milieux, h, n_v)
        elif cle == "trapezes":
            assert y_noeuds is not None
            resultats[cle] = _construire_trapezes(x_noeuds, y_noeuds, h, n_v)
        elif cle == "simpson":
            assert y_noeuds is not None
            resultats[cle] = _construire_simpson(x_noeuds, y_noeuds, h, n_v)

    return resultats
