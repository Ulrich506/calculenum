"""Génération des graphiques Matplotlib pour IntegraNum."""

from __future__ import annotations

import io
from typing import Sequence

import matplotlib
import numpy as np
from matplotlib.mathtext import MathTextParser
from matplotlib.figure import Figure
from matplotlib.patches import Polygon, Rectangle
from matplotlib.ticker import FuncFormatter

matplotlib.use("Agg")

from integranum.erreurs import ResultatConvergence
from integranum.fonctions import FonctionAnalysee
from integranum.presentation import expression_vers_latex, expression_vers_texte_lisible
from integranum.validation import METHODES_DISPONIBLES, ErreurValidation

MAX_POINTS_COURBE = 1000
MAX_SUBDIVISIONS_GRAPHIQUE = 120

PALETTE = {
    "bleu": "#2563EB",
    "bleu_fonce": "#1E3A8A",
    "fond": "#FFFFFF",
    "texte": "#172033",
    "texte_secondaire": "#64748B",
    "grille": "#E2E8F0",
    "succes": "#16A34A",
    "avertissement": "#D97706",
    "erreur": "#DC2626",
    "info": "#0EA5E9",
}

STYLES_METHODES: dict[str, dict[str, str]] = {
    "rectangles_gauche": {"couleur": "#2563EB", "linestyle": "-", "marker": "o"},
    "rectangles_droite": {"couleur": "#0EA5E9", "linestyle": "--", "marker": "s"},
    "rectangles_milieu": {"couleur": "#D97706", "linestyle": "-.", "marker": "^"},
    "trapezes": {"couleur": "#16A34A", "linestyle": ":", "marker": "D"},
    "simpson": {"couleur": "#1E3A8A", "linestyle": "-", "marker": "v"},
}


def _formater_nombre_fr(valeur: float, _position: int | None = None) -> str:
    """Formate les graduations avec une virgule décimale et huit chiffres utiles."""
    return f"{float(valeur):.8g}".replace(".", ",")


def _configurer_axes(ax: matplotlib.axes.Axes, titre: str, xlabel: str, ylabel: str) -> None:
    """Applique un style cohérent, lisible et sobre à un axe Matplotlib."""
    ax.set_facecolor(PALETTE["fond"])
    ax.set_title(titre, fontsize=12, fontweight="bold", color=PALETTE["texte"], pad=10)
    ax.set_xlabel(xlabel, fontsize=10, color=PALETTE["texte"])
    ax.set_ylabel(ylabel, fontsize=10, color=PALETTE["texte"])
    ax.tick_params(colors=PALETTE["texte_secondaire"], labelsize=9)
    ax.xaxis.set_major_formatter(FuncFormatter(_formater_nombre_fr))
    ax.yaxis.set_major_formatter(FuncFormatter(_formater_nombre_fr))
    ax.grid(True, linestyle="--", linewidth=0.6, color=PALETTE["grille"], alpha=0.9)
    ax.axhline(0.0, color=PALETTE["texte_secondaire"], linewidth=0.9, zorder=1)
    for bord in ("top", "right"):
        ax.spines[bord].set_visible(False)
    for bord in ("bottom", "left"):
        ax.spines[bord].set_color(PALETTE["grille"])


def _calculer_courbe_dense(
    fonction: FonctionAnalysee,
    a: float,
    b: float,
    nb_points: int = 500,
) -> tuple[np.ndarray, np.ndarray]:
    """Évalue la fonction sur une grille dense bornée pour le tracé."""
    nb = min(max(200, int(nb_points)), MAX_POINTS_COURBE)
    x_dense = np.linspace(a, b, nb, dtype=np.float64)
    y_dense = np.asarray(fonction(x_dense), dtype=np.float64)
    return x_dense, y_dense


def _mathtext_valide(expression_latex: str) -> bool:
    """Vérifie qu'une expression LaTeX peut être rendue par le moteur mathtext."""
    try:
        MathTextParser("path").parse(f"${expression_latex}$", dpi=72)
    except Exception:
        return False
    return True


def _etiquette_fonction(expression: str) -> str:
    """Construit une étiquette mathématique, avec repli lisible si mathtext échoue."""
    latex = expression_vers_latex(expression)
    if latex is not None and _mathtext_valide(latex):
        return rf"f(x) = ${latex}$"
    return f"f(x) = {expression_vers_texte_lisible(expression)}"


def _ajouter_aire_algebrique(
    ax: matplotlib.axes.Axes,
    x_dense: np.ndarray,
    y_dense: np.ndarray,
) -> None:
    """Met en évidence les contributions positives et négatives de l'intégrale."""
    if np.any(y_dense >= 0.0):
        ax.fill_between(
            x_dense,
            0.0,
            y_dense,
            where=(y_dense >= 0.0),
            interpolate=True,
            color=PALETTE["bleu"],
            alpha=0.1,
            label="Aire algébrique sous f(x) (+)",
            zorder=1.5,
        )
    if np.any(y_dense < 0.0):
        ax.fill_between(
            x_dense,
            0.0,
            y_dense,
            where=(y_dense < 0.0),
            interpolate=True,
            color=PALETTE["erreur"],
            alpha=0.1,
            label="Aire algébrique sous f(x) (-)",
            zorder=1.5,
        )


def _nb_subdivisions_visuelles(n: int, pair_requis: bool = False) -> tuple[int, bool]:
    """Limite le nombre d'éléments géométriques tracés pour préserver la lisibilité."""
    if n <= MAX_SUBDIVISIONS_GRAPHIQUE:
        return n, False
    limite = MAX_SUBDIVISIONS_GRAPHIQUE
    if pair_requis and limite % 2 != 0:
        limite -= 1
    return limite, True


def tracer_fonction(
    fonction: FonctionAnalysee,
    a: float,
    b: float,
    expression: str | None = None,
) -> Figure:
    """Trace la courbe de f(x) et met en évidence l'aire algébrique positive/négative."""
    x_dense, y_dense = _calculer_courbe_dense(fonction, a, b, 500)
    etiquette_fonction = _etiquette_fonction(expression or fonction.expression)

    fig = Figure(figsize=(8.0, 4.3), dpi=120, facecolor=PALETTE["fond"])
    ax = fig.add_subplot(111)

    ax.plot(
        x_dense,
        y_dense,
        color=PALETTE["bleu_fonce"],
        linewidth=2.2,
        label=etiquette_fonction,
        zorder=3,
    )

    if np.any(y_dense >= 0):
        ax.fill_between(
            x_dense,
            0.0,
            y_dense,
            where=(y_dense >= 0),
            interpolate=True,
            color=PALETTE["bleu"],
            alpha=0.18,
            label="Zone positive (+)",
            zorder=2,
        )
    if np.any(y_dense < 0):
        ax.fill_between(
            x_dense,
            0.0,
            y_dense,
            where=(y_dense < 0),
            interpolate=True,
            color=PALETTE["erreur"],
            alpha=0.18,
            label="Zone négative (-)",
            zorder=2,
        )

    _configurer_axes(
        ax,
        f"Courbe de {etiquette_fonction} sur [{_formater_nombre_fr(a)}, {_formater_nombre_fr(b)}]",
        "x",
        "f(x)",
    )
    ax.legend(loc="best", frameon=True, facecolor=PALETTE["fond"], edgecolor=PALETTE["grille"], fontsize=9)
    fig.tight_layout()
    return fig


def tracer_approximation_rectangles(
    fonction: FonctionAnalysee,
    a: float,
    b: float,
    n: int,
    variante: str,
) -> Figure:
    """Trace l'approximation par rectangles (gauche, droite ou milieu)."""
    if variante not in ("rectangles_gauche", "rectangles_droite", "rectangles_milieu"):
        raise ErreurValidation(f"Variante de rectangles inconnue : {variante}")

    n_visuel, tronque = _nb_subdivisions_visuelles(n, pair_requis=False)
    x_dense, y_dense = _calculer_courbe_dense(fonction, a, b, max(400, 4 * n_visuel))
    etiquette_fonction = _etiquette_fonction(fonction.expression)

    x_noeuds = np.linspace(a, b, n_visuel + 1, dtype=np.float64)
    h_visuel = (b - a) / n_visuel

    if variante == "rectangles_gauche":
        x_eval = x_noeuds[:-1]
    elif variante == "rectangles_droite":
        x_eval = x_noeuds[1:]
    else:
        x_eval = 0.5 * (x_noeuds[:-1] + x_noeuds[1:])

    y_eval = np.asarray(fonction(x_eval), dtype=np.float64)

    fig = Figure(figsize=(8.0, 4.3), dpi=120, facecolor=PALETTE["fond"])
    ax = fig.add_subplot(111)
    _ajouter_aire_algebrique(ax, x_dense, y_dense)

    etiquette_pos_ajoutee = False
    etiquette_neg_ajoutee = False

    for i in range(n_visuel):
        hauteur = float(y_eval[i])
        x_gauche = float(x_noeuds[i])
        if hauteur >= 0:
            couleur_face = PALETTE["bleu"]
            couleur_bord = PALETTE["bleu_fonce"]
            label = "Rectangles (+)" if not etiquette_pos_ajoutee else None
            etiquette_pos_ajoutee = True
            y_bas = 0.0
            h_rect = hauteur
        else:
            couleur_face = PALETTE["erreur"]
            couleur_bord = "#991B1B"
            label = "Rectangles (-)" if not etiquette_neg_ajoutee else None
            etiquette_neg_ajoutee = True
            y_bas = hauteur
            h_rect = -hauteur

        rect = Rectangle(
            (x_gauche, y_bas),
            h_visuel,
            h_rect,
            facecolor=couleur_face,
            edgecolor=couleur_bord,
            alpha=0.25,
            linewidth=0.9,
            label=label,
            zorder=2,
        )
        ax.add_patch(rect)

    ax.plot(
        x_dense,
        y_dense,
        color=PALETTE["bleu_fonce"],
        linewidth=2.0,
        label=etiquette_fonction,
        zorder=3,
    )

    if n_visuel <= 60:
        ax.scatter(
            x_eval,
            y_eval,
            color=PALETTE["avertissement"],
            s=24,
            zorder=4,
            label="Points d'évaluation",
        )

    titre = f"{METHODES_DISPONIBLES[variante]} (n = {n})"
    if tronque:
        titre += f" — aperçu à {n_visuel} subdivisions"

    _configurer_axes(ax, titre, "x", "f(x)")
    ax.set_xlim(a, b)
    ax.legend(loc="best", frameon=True, facecolor=PALETTE["fond"], edgecolor=PALETTE["grille"], fontsize=8.5)
    fig.tight_layout()
    return fig


def tracer_approximation_trapezes(
    fonction: FonctionAnalysee,
    a: float,
    b: float,
    n: int,
) -> Figure:
    """Trace l'approximation par la méthode composite des trapèzes."""
    n_visuel, tronque = _nb_subdivisions_visuelles(n, pair_requis=False)
    x_dense, y_dense = _calculer_courbe_dense(fonction, a, b, max(400, 4 * n_visuel))
    etiquette_fonction = _etiquette_fonction(fonction.expression)

    x_noeuds = np.linspace(a, b, n_visuel + 1, dtype=np.float64)
    y_noeuds = np.asarray(fonction(x_noeuds), dtype=np.float64)

    fig = Figure(figsize=(8.0, 4.3), dpi=120, facecolor=PALETTE["fond"])
    ax = fig.add_subplot(111)
    _ajouter_aire_algebrique(ax, x_dense, y_dense)

    etiquette_pos = False
    etiquette_neg = False

    for i in range(n_visuel):
        sommets = np.array(
            [
                [x_noeuds[i], 0.0],
                [x_noeuds[i], y_noeuds[i]],
                [x_noeuds[i + 1], y_noeuds[i + 1]],
                [x_noeuds[i + 1], 0.0],
            ],
            dtype=np.float64,
        )
        moyenne = 0.5 * (y_noeuds[i] + y_noeuds[i + 1])
        if moyenne >= 0:
            couleur_face = PALETTE["succes"]
            couleur_bord = "#15803D"
            label = "Trapèzes (+)" if not etiquette_pos else None
            etiquette_pos = True
        else:
            couleur_face = PALETTE["erreur"]
            couleur_bord = "#991B1B"
            label = "Trapèzes (-)" if not etiquette_neg else None
            etiquette_neg = True

        poly = Polygon(
            sommets,
            closed=True,
            facecolor=couleur_face,
            edgecolor=couleur_bord,
            alpha=0.24,
            linewidth=0.9,
            label=label,
            zorder=2,
        )
        ax.add_patch(poly)

    ax.plot(
        x_noeuds,
        y_noeuds,
        color=PALETTE["succes"],
        linestyle="--",
        linewidth=1.5,
        label="Segments des trapèzes",
        zorder=3,
    )
    ax.plot(
        x_dense,
        y_dense,
        color=PALETTE["bleu_fonce"],
        linewidth=2.0,
        label=etiquette_fonction,
        zorder=4,
    )
    if n_visuel <= 60:
        ax.scatter(
            x_noeuds,
            y_noeuds,
            color=PALETTE["succes"],
            s=22,
            zorder=5,
            label="Nœuds x_i",
        )

    titre = f"Méthode des trapèzes (n = {n})"
    if tronque:
        titre += f" — aperçu à {n_visuel} subdivisions"

    _configurer_axes(ax, titre, "x", "f(x)")
    ax.set_xlim(a, b)
    ax.legend(loc="best", frameon=True, facecolor=PALETTE["fond"], edgecolor=PALETTE["grille"], fontsize=8.5)
    fig.tight_layout()
    return fig


def tracer_approximation_simpson(
    fonction: FonctionAnalysee,
    a: float,
    b: float,
    n: int,
) -> Figure:
    """Trace les paraboles d'interpolation de la méthode composite de Simpson."""
    if n % 2 != 0:
        raise ErreurValidation(
            "La méthode de Simpson nécessite un nombre pair de subdivisions pour le tracé."
        )

    n_visuel, tronque = _nb_subdivisions_visuelles(n, pair_requis=True)
    x_dense, y_dense = _calculer_courbe_dense(fonction, a, b, max(400, 4 * n_visuel))
    etiquette_fonction = _etiquette_fonction(fonction.expression)

    x_noeuds = np.linspace(a, b, n_visuel + 1, dtype=np.float64)
    y_noeuds = np.asarray(fonction(x_noeuds), dtype=np.float64)

    fig = Figure(figsize=(8.0, 4.3), dpi=120, facecolor=PALETTE["fond"])
    ax = fig.add_subplot(111)
    _ajouter_aire_algebrique(ax, x_dense, y_dense)

    ax.plot(
        x_dense,
        y_dense,
        color=PALETTE["bleu_fonce"],
        linewidth=2.1,
        label=etiquette_fonction,
        zorder=4,
    )

    etiquette_parabole = False
    etiquette_pos = False
    etiquette_neg = False

    for k in range(0, n_visuel, 2):
        x0, x1, x2 = x_noeuds[k], x_noeuds[k + 1], x_noeuds[k + 2]
        y0, y1, y2 = y_noeuds[k], y_noeuds[k + 1], y_noeuds[k + 2]

        xs = np.linspace(x0, x2, 24, dtype=np.float64)
        l0 = ((xs - x1) * (xs - x2)) / ((x0 - x1) * (x0 - x2))
        l1 = ((xs - x0) * (xs - x2)) / ((x1 - x0) * (x1 - x2))
        l2 = ((xs - x0) * (xs - x1)) / ((x2 - x0) * (x2 - x1))
        ys = y0 * l0 + y1 * l1 + y2 * l2

        ax.plot(
            xs,
            ys,
            color=PALETTE["avertissement"],
            linestyle="--",
            linewidth=1.6,
            label="Paraboles de Simpson" if not etiquette_parabole else None,
            zorder=5,
        )
        etiquette_parabole = True

        if np.any(ys >= 0):
            ax.fill_between(
                xs,
                0.0,
                ys,
                where=(ys >= 0),
                interpolate=True,
                color=PALETTE["bleu"],
                alpha=0.18,
                label="Aire sous parabole (+)" if not etiquette_pos else None,
                zorder=2,
            )
            etiquette_pos = True
        if np.any(ys < 0):
            ax.fill_between(
                xs,
                0.0,
                ys,
                where=(ys < 0),
                interpolate=True,
                color=PALETTE["erreur"],
                alpha=0.18,
                label="Aire sous parabole (-)" if not etiquette_neg else None,
                zorder=2,
            )
            etiquette_neg = True

        ax.vlines(
            [x0, x2],
            ymin=0.0,
            ymax=[y0, y2],
            colors=PALETTE["texte_secondaire"],
            linestyles=":",
            linewidth=0.8,
            zorder=3,
        )

    if n_visuel <= 60:
        ax.scatter(
            x_noeuds,
            y_noeuds,
            color=PALETTE["avertissement"],
            s=22,
            zorder=6,
            label="Points de collocation",
        )

    titre = f"Méthode de Simpson par paraboles (n = {n})"
    if tronque:
        titre += f" — aperçu à {n_visuel} subdivisions"

    _configurer_axes(ax, titre, "x", "f(x)")
    ax.set_xlim(a, b)
    ax.legend(loc="best", frameon=True, facecolor=PALETTE["fond"], edgecolor=PALETTE["grille"], fontsize=8.5)
    fig.tight_layout()
    return fig


def tracer_convergence(
    resultat_convergence: ResultatConvergence,
    type_erreur: str = "absolue",
) -> Figure:
    """Trace l'évolution de l'erreur en fonction de n (avec gestion sûre des erreurs nulles)."""
    fig = Figure(figsize=(8.0, 4.4), dpi=120, facecolor=PALETTE["fond"])
    ax = fig.add_subplot(111)

    utiliser_relative = type_erreur == "relative"
    nom_axe_y = "Erreur relative" if utiliser_relative else "Erreur absolue"

    series_valides: list[tuple[str, list[int], list[float], bool]] = []
    au_moins_un_positif = False
    au_moins_un_zero = False

    for cle in resultat_convergence.methodes:
        xs: list[int] = []
        ys: list[float] = []
        a_des_zeros = False

        for pt in resultat_convergence.points:
            if cle not in pt.erreurs_absolues:
                continue
            val = (
                pt.erreurs_relatives.get(cle)
                if utiliser_relative
                else pt.erreurs_absolues.get(cle)
            )
            if val is None:
                continue
            if val > 0.0:
                xs.append(pt.n)
                ys.append(val)
                au_moins_un_positif = True
            else:
                a_des_zeros = True
                au_moins_un_zero = True

        series_valides.append((cle, xs, ys, a_des_zeros))

    if au_moins_un_positif:
        for cle, xs, ys, a_des_zeros in series_valides:
            if not xs:
                continue
            style = STYLES_METHODES[cle]
            libelle = METHODES_DISPONIBLES[cle]
            if a_des_zeros:
                libelle += " (points E=0 masqués)"
            ax.plot(
                xs,
                ys,
                color=style["couleur"],
                linestyle=style["linestyle"],
                marker=style["marker"],
                linewidth=1.8,
                markersize=6,
                label=libelle,
                zorder=3,
            )

        ax.set_xscale("log")
        ax.set_yscale("log")
        titre = f"Convergence des méthodes ({nom_axe_y.lower()}, échelle log-log)"
        if au_moins_un_zero:
            ax.text(
                0.02,
                0.03,
                "Note : les erreurs exactement nulles (E = 0) sont omises en échelle logarithmique.",
                transform=ax.transAxes,
                fontsize=8.5,
                color=PALETTE["texte_secondaire"],
            )
    else:
        # Cas où toutes les erreurs sont nulles ou la référence est nulle en relatif
        for cle in resultat_convergence.methodes:
            xs_lin: list[int] = []
            ys_lin: list[float] = []
            for pt in resultat_convergence.points:
                if cle in pt.erreurs_absolues:
                    val = (
                        pt.erreurs_relatives.get(cle)
                        if utiliser_relative
                        else pt.erreurs_absolues.get(cle)
                    )
                    if val is not None:
                        xs_lin.append(pt.n)
                        ys_lin.append(val)
            if xs_lin:
                style = STYLES_METHODES[cle]
                ax.plot(
                    xs_lin,
                    ys_lin,
                    color=style["couleur"],
                    linestyle=style["linestyle"],
                    marker=style["marker"],
                    linewidth=1.8,
                    markersize=6,
                    label=METHODES_DISPONIBLES[cle],
                )
        ax.set_xscale("log")
        if utiliser_relative and abs(resultat_convergence.reference) <= 1e-12:
            message = "Erreur relative non définie (valeur de référence nulle)."
        else:
            message = "Erreur nulle sur l'ensemble des subdivisions (méthode exacte)."
        ax.text(
            0.5,
            0.5,
            message,
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=10,
            color=PALETTE["texte_secondaire"],
            bbox={"boxstyle": "round,pad=0.5", "facecolor": "#F8FAFC", "edgecolor": PALETTE["grille"]},
        )
        titre = f"Convergence des méthodes ({nom_axe_y.lower()})"

    _configurer_axes(ax, titre, "Nombre de subdivisions (n)", nom_axe_y)
    ax.set_xticks(list(resultat_convergence.subdivisions))
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(loc="best", frameon=True, facecolor=PALETTE["fond"], edgecolor=PALETTE["grille"], fontsize=8.5)
    fig.tight_layout()
    return fig


def tracer_toutes_approximations(
    fonction: FonctionAnalysee,
    a: float,
    b: float,
    n: int,
    methodes: Sequence[str],
) -> dict[str, Figure]:
    """Génère les figures d'approximation pour chaque méthode sélectionnée."""
    figures: dict[str, Figure] = {}
    for cle in methodes:
        if cle in ("rectangles_gauche", "rectangles_droite", "rectangles_milieu"):
            figures[cle] = tracer_approximation_rectangles(fonction, a, b, n, cle)
        elif cle == "trapezes":
            figures[cle] = tracer_approximation_trapezes(fonction, a, b, n)
        elif cle == "simpson":
            figures[cle] = tracer_approximation_simpson(fonction, a, b, n)
    return figures


def figure_vers_png_bytes(fig: Figure) -> bytes:
    """Convertit une figure Matplotlib en octets PNG pour l'export."""
    tampon = io.BytesIO()
    fig.savefig(tampon, format="png", dpi=150, bbox_inches="tight")
    tampon.seek(0)
    return tampon.getvalue()
