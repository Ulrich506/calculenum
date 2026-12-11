"""Application web pédagogique IntegraNum (interface Streamlit)."""

from __future__ import annotations

import csv
import hashlib
import io
import logging
import math
import re
import sys
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

# Assure l'import du package src/integranum même sans installation éditable
_RACINE = Path(__file__).resolve().parent
_CHEMIN_SRC = _RACINE / "src"
if str(_CHEMIN_SRC) not in sys.path:
    sys.path.insert(0, str(_CHEMIN_SRC))

from integranum.erreurs import construire_tableau_comparatif, etudier_convergence
from integranum.fonctions import (
    EXEMPLES_FONCTIONS,
    ErreurDomaineMathematique,
    ErreurExpression,
    ErreurIntegraNum,
    compiler_expression,
)
from integranum.graphiques import (
    figure_vers_png_bytes,
    tracer_approximation_rectangles,
    tracer_approximation_simpson,
    tracer_approximation_trapezes,
    tracer_convergence,
    tracer_fonction,
)
from integranum.methodes import executer_methodes
from integranum.presentation import expression_vers_latex, expression_vers_texte_lisible
from integranum.reference import ErreurReference, calculer_reference
from integranum.validation import (
    METHODES_DISPONIBLES,
    ORDRE_METHODES,
    ErreurValidation,
    valider_parametres,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("integranum.app")

ONGLETS_APPLICATION = (
    "1. Équation et paramètres",
    "2. Calcul et résultat",
)
SOUS_TITRE_APPLICATION = "Calcul et visualisation d'intégrales définies"
PHRASE_OBJECTIF_APPLICATION = (
    "Approchez une intégrale définie par une méthode numérique, suivez chaque étape "
    "du calcul et comparez le résultat à une valeur de référence."
)
MESSAGE_CHARGEMENT = "Calcul en cours…"
# Largeur maximale des graphiques; Streamlit la réduit si l'écran est plus étroit.
LARGEUR_GRAPHIQUE_PX = 720
EXPLICATIONS_METHODES: dict[str, tuple[str, str]] = {
    "rectangles_gauche": (
        "Rectangles à gauche",
        r"I \approx h\sum_{i=0}^{n-1} f(a+ih)",
    ),
    "rectangles_droite": (
        "Rectangles à droite",
        r"I \approx h\sum_{i=1}^{n} f(a+ih)",
    ),
    "rectangles_milieu": (
        "Rectangles au point milieu",
        r"I \approx h\sum_{i=0}^{n-1} f\left(a+\left(i+\frac{1}{2}\right)h\right)",
    ),
    "trapezes": (
        "Trapèzes composites",
        r"I \approx \frac{h}{2}\left[f(x_0)+2\sum_{i=1}^{n-1}f(x_i)+f(x_n)\right]",
    ),
    "simpson": (
        "Simpson composite",
        r"I \approx \frac{h}{3}\left[f(x_0)+4\sum_{j=1}^{n/2}f(x_{2j-1})+2\sum_{j=1}^{n/2-1}f(x_{2j})+f(x_n)\right]",
    ),
}
st.set_page_config(
    page_title=f"IntegraNum — {SOUS_TITRE_APPLICATION}",
    page_icon="∫",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def _injecter_styles() -> None:
    """Applique une mise en page sobre et cohérente sans sélecteurs internes fragiles."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 2rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _initialiser_etat_session() -> None:
    """Initialise les valeurs par défaut de la session Streamlit."""
    exemple_defaut = EXEMPLES_FONCTIONS[0]
    valeurs_defaut: dict[str, Any] = {
        "expr_input": expression_vers_texte_lisible(exemple_defaut.expression),
        "a_input": float(exemple_defaut.a),
        "b_input": float(exemple_defaut.b),
        "n_input": int(exemple_defaut.n_defaut),
        "dernier_resultat": None,
        "derniere_erreur": None,
        "onglet_actif": ONGLETS_APPLICATION[0],
        "message_succes": None,
        "methode_input": "simpson",
        "comparer_autres_methodes": False,
        "exemple_rapide": "— Choisir un exemple —",
    }
    for cle, val in valeurs_defaut.items():
        if cle not in st.session_state:
            st.session_state[cle] = val



def _appliquer_exemple_rapide() -> None:
    """Copie les paramètres de l'exemple choisi dans les champs de saisie."""
    nom_exemple = st.session_state.get("exemple_rapide")
    exemple = next(
        (element for element in EXEMPLES_FONCTIONS if element.nom == nom_exemple),
        None,
    )
    if exemple is None:
        return
    st.session_state["expr_input"] = expression_vers_texte_lisible(exemple.expression)
    st.session_state["a_input"] = float(exemple.a)
    st.session_state["b_input"] = float(exemple.b)
    st.session_state["n_input"] = int(exemple.n_defaut)


def _signature_calcul(
    expression: str,
    a: float,
    b: float,
    n: int,
    methodes: list[str] | tuple[str, ...],
    methode_principale: str,
) -> tuple[Any, ...]:
    """Signature des entrées nécessaires pour détecter des résultats devenus périmés."""
    return (
        expression.strip(),
        float(a),
        float(b),
        int(n),
        tuple(methodes),
        methode_principale,
    )


def _generer_csv_resultats(donnees: dict[str, Any]) -> bytes:
    """Produit un fichier CSV UTF-8 (avec BOM pour Excel) du tableau comparatif."""
    tampon = io.StringIO()
    ecrivain = csv.writer(tampon, delimiter=";")
    ecrivain.writerow(["Fonction", expression_vers_texte_lisible(donnees["expression"])])
    ecrivain.writerow(["Borne a", donnees["a"]])
    ecrivain.writerow(["Borne b", donnees["b"]])
    ecrivain.writerow(["Subdivisions n", donnees["n"]])
    ecrivain.writerow(["Pas h", donnees["h"]])
    ecrivain.writerow(["Valeur de référence (SciPy quad)", f"{donnees['reference'].valeur:.12g}"])
    ecrivain.writerow([])
    ecrivain.writerow(["Méthode", "Approximation", "Erreur absolue", "Erreur relative", "Statut"])
    for ligne in donnees["tableau"]:
        ecrivain.writerow(
            [
                ligne.methode,
                f"{ligne.approximation:.12g}",
                f"{ligne.erreur_absolue:.6e}",
                ligne.erreur_relative_affichee,
                ligne.statut,
            ]
        )
    return ("\ufeff" + tampon.getvalue()).encode("utf-8")


def _executer_calcul(
    expression: str,
    a: float,
    b: float,
    n: int,
    methodes: list[str],
    methode_principale: str,
) -> None:
    """Orchestre la validation, les calculs numériques et la gestion propre des erreurs."""
    try:
        params = valider_parametres(expression, a, b, n, methodes)
        resultats = executer_methodes(
            params.fonction, params.a, params.b, params.n, params.methodes
        )
        ref = calculer_reference(params.fonction, params.a, params.b)
        tableau = construire_tableau_comparatif(resultats, ref.valeur)

        st.session_state["dernier_resultat"] = {
            "params": params,
            "expression": params.expression,
            "a": params.a,
            "b": params.b,
            "n": params.n,
            "h": (params.b - params.a) / params.n,
            "resultats": resultats,
            "reference": ref,
            "tableau": tableau,
            "methode_principale": methode_principale,
            "comparer_autres_methodes": bool(
                st.session_state.get("comparer_autres_methodes", False)
            ),
            "signature": _signature_calcul(
                params.expression,
                params.a,
                params.b,
                params.n,
                params.methodes,
                methode_principale,
            ),
        }
        st.session_state["derniere_erreur"] = None

    except (ErreurValidation, ErreurExpression) as exc:
        logger.info("Erreur de saisie/validation : %s", exc)
        st.session_state["derniere_erreur"] = ("validation", str(exc))
    except ErreurDomaineMathematique as exc:
        logger.info("Erreur de domaine mathématique : %s", exc)
        st.session_state["derniere_erreur"] = ("domaine", str(exc))
    except ErreurReference as exc:
        logger.warning("Erreur de calcul de référence : %s", exc)
        st.session_state["derniere_erreur"] = ("reference", str(exc))
    except ErreurIntegraNum as exc:
        logger.warning("Erreur contrôlée IntegraNum : %s", exc)
        st.session_state["derniere_erreur"] = ("calcul", str(exc))
    except Exception:
        logger.exception("Erreur inattendue lors du calcul.")
        st.session_state["derniere_erreur"] = (
            "inattendue",
            "Une erreur inattendue est survenue pendant le calcul. Vérifiez vos paramètres et réessayez.",
        )


def _methodes_depuis_session() -> list[str]:
    """Retourne la méthode demandée, éventuellement suivie des méthodes comparées."""
    methode_principale = str(st.session_state.get("methode_input", "simpson"))
    if st.session_state.get("comparer_autres_methodes", False):
        return list(ORDRE_METHODES)
    return [methode_principale]


def _calculer_depuis_session() -> None:
    """Lance les valeurs actuellement saisies et sélectionne la vue adaptée."""
    methode_principale = str(st.session_state.get("methode_input", "simpson"))
    with st.spinner(MESSAGE_CHARGEMENT):
        _executer_calcul(
            expression=str(st.session_state.get("expr_input", "")),
            a=float(st.session_state.get("a_input", 0.0)),
            b=float(st.session_state.get("b_input", 1.0)),
            n=int(st.session_state.get("n_input", 10)),
            methodes=_methodes_depuis_session(),
            methode_principale=methode_principale,
        )
    if st.session_state.get("derniere_erreur"):
        st.session_state["message_succes"] = None
        st.session_state["onglet_actif"] = ONGLETS_APPLICATION[0]
    else:
        st.session_state["message_succes"] = "Calcul terminé."
        st.session_state["onglet_actif"] = ONGLETS_APPLICATION[1]


def _aller_a_equation() -> None:
    """Ouvre la vue de saisie depuis les vues de résultats."""
    st.session_state["onglet_actif"] = ONGLETS_APPLICATION[0]


def _afficher_formulaire_calcul() -> bool:
    """Affiche la saisie, son aperçu mathématique en direct et lance le calcul."""
    st.subheader("Paramètres du calcul")
    st.selectbox(
        "Exemples rapides",
        options=["— Choisir un exemple —", *(exemple.nom for exemple in EXEMPLES_FONCTIONS)],
        key="exemple_rapide",
        on_change=_appliquer_exemple_rapide,
        format_func=expression_vers_texte_lisible,
    )

    expression_col, _ = st.columns([3, 2])
    with expression_col:
        expression = st.text_input(
            "Expression f(x)", key="expr_input", placeholder="x^2", width="stretch",
            help="Variable x; multiplication explicite, par exemple 2*x. Puissance : ^ ou exposants Unicode; ln est accepté.",
        )

    colonnes_parametres = st.columns([1, 1, 1, 3])
    with colonnes_parametres[0]:
        a = st.number_input(
            "Borne inférieure a", key="a_input", step=1.0, format="%.6g",
        )
    with colonnes_parametres[1]:
        b = st.number_input(
            "Borne supérieure b", key="b_input", step=1.0, format="%.6g",
        )
    with colonnes_parametres[2]:
        n = st.number_input(
            "Subdivisions n", min_value=1, max_value=100_000, step=1,
            key="n_input", format="%d", help="Simpson nécessite un nombre pair.",
        )
    with colonnes_parametres[3]:
        st.selectbox(
            "Méthode d'intégration",
            options=ORDRE_METHODES,
            format_func=lambda cle: METHODES_DISPONIBLES[cle],
            key="methode_input",
        )
    st.checkbox(
        "Comparer avec les autres méthodes",
        key="comparer_autres_methodes",
    )

    erreur_apercu: str | None = None
    expression_latex = None
    try:
        compiler_expression(expression)
        expression_latex = expression_vers_latex(expression)
        if not math.isfinite(float(a)) or not math.isfinite(float(b)):
            erreur_apercu = "Les bornes a et b doivent être des nombres finis."
        elif a >= b:
            erreur_apercu = (
                "La borne inférieure a doit être strictement inférieure à la borne supérieure b."
            )
    except ErreurExpression as exc:
        erreur_apercu = str(exc)

    if erreur_apercu:
        st.error(erreur_apercu)
    elif expression_latex is not None:
        st.latex(
            rf"I=\int_{{{_nombre_latex(float(a))}}}^{{{_nombre_latex(float(b))}}}"
            rf"\left({expression_latex}\right)\,dx"
        )
        st.caption(f"Subdivisions prévues : n = {int(n)}")
    else:
        st.info("L'aperçu LaTeX n'est pas disponible pour cette expression.")

    if st.session_state.get("methode_input") == "simpson" and int(n) % 2 != 0:
        st.warning("Avec la méthode de Simpson, n doit être pair.")

    with st.expander("Aide : comment écrire l'équation"):
        st.markdown(
            """
            Exemples : `x^2`, `2*x+1`, `sin(x)`, `exp(-x^2)`, `sqrt(x)`.  
            Fonctions autorisées : `sin`, `cos`, `tan`, `exp`, `log` (ou `ln`), `sqrt`, `abs`.  
            Constantes : `pi`, `e`. Utilisez `*` pour multiplier (`2*x`) et `^` ou un exposant Unicode pour une puissance.
            """
        )

    st.button(
        "Calculer", type="primary",
        on_click=_calculer_depuis_session, key="btn_calculer",
    )

    erreur = st.session_state.get("derniere_erreur")
    if erreur and erreur[1] != erreur_apercu:
        st.error(erreur[1])
    return False


def _afficher_tableau_comparatif(donnees: dict[str, Any], *, exporter: bool = True) -> None:
    """Affiche les approximations calculées et leurs erreurs face à SciPy."""
    lignes_df = [
        {
            "Méthode": ligne.methode,
            "Valeur approchée": _nombre_tableau(ligne.approximation),
            "Erreur absolue": _nombre_tableau(ligne.erreur_absolue),
            "Erreur relative": _formater_erreur_tableau(ligne.erreur_relative),
        }
        for ligne in donnees["tableau"]
    ]
    df = pd.DataFrame(lignes_df)
    st.dataframe(df, width="stretch", hide_index=True)

    if exporter:
        st.download_button(
            label="Exporter les résultats (CSV)",
            data=_generer_csv_resultats(donnees),
            file_name="integranum_resultats.csv",
            mime="text/csv",
        )


def _afficher_image_centree(png_bytes: bytes, texte_alternatif: str, cle: str | None = None) -> None:
    """Affiche un graphique centré, à largeur limitée (réduite sur petit écran)."""
    # Une clé propre au calcul force Streamlit à remplacer les images après recalcul.
    with st.container(key=cle, horizontal_alignment="center"):
        st.image(png_bytes, width=LARGEUR_GRAPHIQUE_PX, alt=texte_alternatif)


def _afficher_figure_avec_export(
    fig: plt.Figure,
    nom_fichier: str,
    cle_bouton: str,
    cle_rendu: str,
) -> None:
    """Affiche une figure Matplotlib, propose son export PNG puis la ferme proprement."""
    try:
        png_bytes = figure_vers_png_bytes(fig)
        # Un conteneur propre au calcul force Streamlit à remplacer les images après recalcul.
        _afficher_image_centree(png_bytes, f"Graphique {nom_fichier}", cle=cle_rendu)
        st.download_button(
            label="Télécharger le graphique (PNG)",
            data=png_bytes,
            file_name=nom_fichier,
            mime="image/png",
            key=cle_bouton,
        )
    finally:
        plt.close(fig)


def _construire_figure_approximation(donnees: dict[str, Any], cle: str) -> plt.Figure:
    """Construit la figure géométrique correspondant à une méthode calculée."""
    params = donnees["params"]
    if cle in ("rectangles_gauche", "rectangles_droite", "rectangles_milieu"):
        return tracer_approximation_rectangles(
            params.fonction, params.a, params.b, params.n, cle
        )
    if cle == "trapezes":
        return tracer_approximation_trapezes(
            params.fonction, params.a, params.b, params.n
        )
    return tracer_approximation_simpson(
        params.fonction, params.a, params.b, params.n
    )


def _afficher_graphique_approximation(donnees: dict[str, Any], *, exporter: bool) -> None:
    """Trace l'approximation de la méthode principale, sans sélecteur séparé."""
    signature_visuelle = hashlib.sha1(repr(donnees["signature"]).encode("utf-8")).hexdigest()[:12]
    choix_methode = donnees["methode_principale"]
    try:
        figure = _construire_figure_approximation(donnees, choix_methode)
        if exporter:
            _afficher_figure_avec_export(
                figure,
                f"integranum_{choix_methode}.png",
                f"dl_png_{choix_methode}",
                f"graphique-approximation-{signature_visuelle}-{choix_methode}",
            )
        else:
            try:
                _afficher_image_centree(
                    figure_vers_png_bytes(figure),
                    f"Approximation graphique — {METHODES_DISPONIBLES[choix_methode]}",
                )
            finally:
                plt.close(figure)
    except Exception as exc:
        logger.exception("Erreur lors du tracé d'approximation : %s", exc)
        st.error("Impossible de tracer l'approximation pour cette méthode.")


def _afficher_courbe_fonction(donnees: dict[str, Any]) -> None:
    """Affiche la courbe de la fonction avec son aire algébrique."""
    try:
        figure = tracer_fonction(
            donnees["params"].fonction,
            donnees["a"],
            donnees["b"],
            expression=donnees["expression"],
        )
        try:
            _afficher_image_centree(
                figure_vers_png_bytes(figure),
                "Courbe de f(x) et aire algébrique sur l'intervalle d'intégration",
            )
        finally:
            plt.close(figure)
    except Exception as exc:
        logger.exception("Erreur lors du tracé de la fonction : %s", exc)
        st.error("Impossible de tracer la courbe de la fonction.")


def _afficher_points_calcul(donnees: dict[str, Any]) -> None:
    """Affiche les points réellement évalués et conservés dans le résultat moteur."""
    resultats = donnees["resultats"]
    if not resultats:
        st.info("Aucune méthode n'a produit de points à afficher.")
        return

    cle = donnees["methode_principale"]
    resultat = resultats[cle]
    if cle == "rectangles_milieu":
        formule_point = r"m_i = a+\left(i+\frac{1}{2}\right)h"
        colonnes = {"i": "i", "xᵢ": "mᵢ", "f(xᵢ)": "f(mᵢ)"}
    else:
        formule_point = r"x_i = a + ih"
        colonnes = {"i": "i", "xᵢ": "xᵢ", "f(xᵢ)": "f(xᵢ)"}
    st.latex(formule_point)

    quantite_max = int(resultat.points_apercu.size)
    indices = resultat.indices_apercu
    if resultat.apercu_tronque:
        selection = list(range(min(5, quantite_max))) + list(range(max(5, quantite_max - 5), quantite_max))
    else:
        selection = list(range(quantite_max))
    lignes = []
    for position in selection:
        if resultat.apercu_tronque and position == quantite_max - 5:
            lignes.append({"i": "…", "xᵢ": "…", "f(xᵢ)": "…"})
        lignes.append({
            colonnes["i"]: int(indices[position]),
            colonnes["xᵢ"]: _nombre_tableau(resultat.points_apercu[position]),
            colonnes["f(xᵢ)"]: _nombre_tableau(resultat.valeurs_apercu[position]),
        })
    df = pd.DataFrame(lignes)
    st.dataframe(df, width="stretch", hide_index=True)
    if resultat.apercu_tronque:
        st.caption(
            f"{resultat.nb_points_total} points évalués; affichage des 5 premiers et 5 derniers."
        )


def _nombre_latex(valeur: float) -> str:
    """Formate un réel pour LaTeX avec une précision lisible et une virgule décimale."""
    texte = f"{float(valeur):.8g}"
    if "e" in texte:
        mantisse, exposant = texte.split("e")
        return rf"{mantisse.replace('.', '{,}')}\times 10^{{{int(exposant)}}}"
    return texte.replace(".", "{,}")


def _nombre_tableau(valeur: float) -> str:
    """Formate un réel compactement avec une virgule décimale dans les tableaux."""
    return f"{float(valeur):.8g}".replace(".", ",")


def _formater_erreur_tableau(valeur: float | None) -> str:
    """Formate l'erreur relative avec la même précision et la même virgule."""
    if valeur is None:
        return "Non définie"
    return f"{_nombre_tableau(valeur)} ({_nombre_tableau(valeur * 100)} %)"


def _expression_evaluee(latex_expression: str, point: float) -> str:
    """Substitue x par un point sans réévaluer la fonction hors du moteur."""
    valeur_x = rf"\left({_nombre_latex(point)}\right)"
    return re.sub(
        r"(?<![A-Za-z])x(?![A-Za-z])", lambda _correspondance: valeur_x, latex_expression
    )


def _somme_substitutions(
    expression: str,
    points: Any,
    limite: int = 10,
) -> str:
    """Rend les termes issus des points moteur, en limitant les sommes longues."""
    points = list(points)
    if not points:
        return "0"
    if len(points) <= limite:
        return "+".join(_expression_evaluee(expression, point) for point in points)
    debut = "+".join(_expression_evaluee(expression, point) for point in points[:4])
    fin = "+".join(_expression_evaluee(expression, point) for point in points[-3:])
    return rf"{debut}+\cdots+{fin}\quad({len(points)}\ termes)"


def _afficher_etapes_methodes(donnees: dict[str, Any]) -> None:
    """Affiche les formules puis leurs substitutions depuis les résultats du moteur."""
    resultats = donnees["resultats"]
    expression = expression_vers_latex(donnees["expression"]) or r"f(x)"
    cle = donnees["methode_principale"]
    nom, formule = EXPLICATIONS_METHODES[cle]
    resultat = resultats[cle]
    st.markdown(f"**{nom}**")
    st.latex(formule)
    sommes = resultat.sommes_intermediaires
    points = resultat.points_apercu
    h = donnees["h"]
    if cle in {"rectangles_gauche", "rectangles_droite", "rectangles_milieu"}:
        nom_somme = next(iter(sommes))
        notation_points = r"f(m_i)" if cle == "rectangles_milieu" else r"f(x_i)"
        terme = _somme_substitutions(expression, points)
        if resultat.apercu_tronque:
            st.caption(f"Substitution sur un aperçu; la somme complète porte sur {resultat.nb_points_total} points.")
        st.latex(rf"I\approx {_nombre_latex(h)}\left[{terme}\right]")
        st.latex(
            rf"\sum {notation_points}={_nombre_latex(sommes[nom_somme])},\qquad "
            rf"I\approx {_nombre_latex(h)}\times {_nombre_latex(sommes[nom_somme])}="
            rf"{_nombre_latex(resultat.valeur)}"
        )
    elif cle == "trapezes":
        somme_interieure = sommes["somme_interieure"]
        interieur = _somme_substitutions(expression, points[1:-1])
        debut = _expression_evaluee(expression, donnees["a"])
        fin = _expression_evaluee(expression, donnees["b"])
        if resultat.apercu_tronque:
            interieur = rf"\sum_{{i=1}}^{{n-1}} f(x_i)={_nombre_latex(somme_interieure)}"
        st.latex(
            rf"I\approx\frac{{{_nombre_latex(h)}}}{{2}}\left["
            rf"{debut}+2\left({interieur}\right)+{fin}\right]"
        )
        st.latex(
            rf"I\approx\frac{{{_nombre_latex(h)}}}{{2}}\left["
            rf"{_nombre_latex(sommes['f(x_0)'])}+2({_nombre_latex(somme_interieure)})"
            rf"+{_nombre_latex(sommes['f(x_n)'])}\right]={_nombre_latex(resultat.valeur)}"
        )
    else:
        debut = _expression_evaluee(expression, donnees["a"])
        fin = _expression_evaluee(expression, donnees["b"])
        if resultat.apercu_tronque:
            impairs = rf"\sum_{{i\ impair}}f(x_i)={_nombre_latex(sommes['somme_indices_impairs'])}"
            pairs = rf"\sum_{{i\ pair}}f(x_i)={_nombre_latex(sommes['somme_indices_pairs_interieurs'])}"
        else:
            impairs = _somme_substitutions(expression, points[1:-1:2])
            pairs = _somme_substitutions(expression, points[2:-1:2])
        st.latex(
            rf"I\approx\frac{{{_nombre_latex(h)}}}{{3}}\left["
            rf"{debut}+4\left({impairs}\right)+2\left({pairs}\right)+{fin}\right]"
        )
        st.latex(
            rf"I\approx\frac{{{_nombre_latex(h)}}}{{3}}\left["
            rf"{_nombre_latex(sommes['f(x_0)'])}+4({_nombre_latex(sommes['somme_indices_impairs'])})"
            rf"+2({_nombre_latex(sommes['somme_indices_pairs_interieurs'])})"
            rf"+{_nombre_latex(sommes['f(x_n)'])}\right]={_nombre_latex(resultat.valeur)}"
        )


def _afficher_details_complets(donnees: dict[str, Any]) -> None:
    """Présente le calcul dans un ordre numéroté, de la fonction aux graphiques."""
    st.subheader("Étape 1 — Fonction étudiée")
    st.caption("L'expression saisie définit la fonction f.")
    latex_fonction = expression_vers_latex(donnees["expression"])
    if latex_fonction is None:
        st.latex(r"f(x) = \text{Expression non représentable en LaTeX}")
        integrande = r"f(x)"
    else:
        st.latex(rf"f(x) = {latex_fonction}")
        integrande = latex_fonction

    st.subheader("Étape 2 — Intégrale à calculer")
    st.caption("On calcule l'intégrale algébrique de f entre les bornes saisies.")
    st.latex(
        rf"I=\int_{{{_nombre_latex(donnees['a'])}}}^{{{_nombre_latex(donnees['b'])}}}"
        rf"\left({integrande}\right)\,dx"
    )

    st.subheader("Étape 3 — Subdivision de l'intervalle")
    st.caption("L'intervalle est partagé en n subdivisions de largeur h.")
    st.latex(rf"a={_nombre_latex(donnees['a'])},\quad b={_nombre_latex(donnees['b'])},\quad n={donnees['n']}")
    st.latex(r"h=\frac{b-a}{n}")
    st.latex(
        rf"h=\frac{{{_nombre_latex(donnees['b'])}-{_nombre_latex(donnees['a'])}}}"
        rf"{{{donnees['n']}}}={_nombre_latex(donnees['h'])}"
    )

    st.subheader("Étape 4 — Points de calcul")
    st.caption("Les abscisses et f(xᵢ) sont celles réellement évaluées par le moteur.")
    _afficher_points_calcul(donnees)

    st.subheader("Étape 5 — Calcul numérique")
    st.caption("La formule de la méthode choisie est remplacée par les valeurs calculées.")
    _afficher_etapes_methodes(donnees)

    st.subheader("Étape 6 — Résultat et vérification")
    resultat = donnees["resultats"][donnees["methode_principale"]]
    ligne = next(
        item for item in donnees["tableau"]
        if item.cle == donnees["methode_principale"]
    )
    with st.container(border=True):
        st.markdown(f"### I ≈ {_nombre_tableau(resultat.valeur)}")
        st.caption(METHODES_DISPONIBLES[donnees["methode_principale"]])

    reference = donnees["reference"].valeur
    st.caption("La référence SciPy est numérique et ne constitue pas une valeur exacte garantie.")
    st.latex(rf"I_{{\mathrm{{ref}}}}\approx {_nombre_latex(reference)}\quad\text{{(SciPy)}}")
    st.latex(
        rf"E_{{\mathrm{{abs}}}}=|I_{{\mathrm{{ref}}}}-I|="
        rf"|{_nombre_latex(reference)}-{_nombre_latex(resultat.valeur)}|="
        rf"{_nombre_latex(ligne.erreur_absolue)}"
    )
    if ligne.erreur_relative is None:
        st.caption("Erreur relative : Non définie (référence nulle ou quasi nulle).")
    else:
        st.latex(
            rf"E_{{\mathrm{{rel}}}}=\frac{{E_{{\mathrm{{abs}}}}}}{{|I_{{\mathrm{{ref}}}}|}}="
            rf"\frac{{{_nombre_latex(ligne.erreur_absolue)}}}"
            rf"{{|{_nombre_latex(reference)}|}}={_nombre_latex(ligne.erreur_relative)}"
        )

    st.subheader("Étape 7 — Courbe")
    st.caption("Fonction et aire algébrique sur l'intervalle d'intégration.")
    _afficher_courbe_fonction(donnees)
    st.caption(
        f"Approximation géométrique — {METHODES_DISPONIBLES[donnees['methode_principale']]}"
    )
    _afficher_graphique_approximation(donnees, exporter=False)

    if donnees["comparer_autres_methodes"]:
        with st.expander("Comparer avec les autres méthodes (facultatif)"):
            st.markdown("#### Tableau comparatif")
            _afficher_tableau_comparatif(donnees, exporter=True)
            st.markdown("#### Étude de convergence")
            try:
                convergence = etudier_convergence(
                    donnees["params"].fonction,
                    donnees["a"],
                    donnees["b"],
                    tuple(donnees["resultats"]),
                    reference,
                )
                figure_convergence = tracer_convergence(convergence)
                _afficher_figure_avec_export(
                    figure_convergence,
                    "integranum_convergence.png",
                    "dl_png_convergence",
                    f"graphique-convergence-{hashlib.sha1(repr(donnees['signature']).encode('utf-8')).hexdigest()[:12]}",
                )
            except Exception as exc:
                logger.exception("Erreur lors du calcul ou du tracé de convergence : %s", exc)
                st.error("Impossible de présenter l'étude de convergence pour ce calcul.")
            st.markdown("#### Export du graphique de la méthode")
            _afficher_graphique_approximation(donnees, exporter=True)


def _donnees_calcul_courant() -> dict[str, Any] | None:
    """Retourne le dernier résultat seulement si les champs visibles lui correspondent."""
    donnees = st.session_state.get("dernier_resultat")
    if donnees is None or st.session_state.get("derniere_erreur") is not None:
        return None
    methode_principale = str(st.session_state.get("methode_input", "simpson"))
    signature = _signature_calcul(
        str(st.session_state.get("expr_input", "")),
        float(st.session_state.get("a_input", 0.0)),
        float(st.session_state.get("b_input", 1.0)),
        int(st.session_state.get("n_input", 10)),
        _methodes_depuis_session(),
        methode_principale,
    )
    return donnees if donnees.get("signature") == signature else None


def _afficher_barre_recapitulative(donnees: dict[str, Any], suffixe: str) -> None:
    """Rappelle en une ligne les paramètres du résultat visible et ouvre la saisie."""
    methode = METHODES_DISPONIBLES[donnees["methode_principale"]]
    latex_fonction = expression_vers_latex(donnees["expression"])
    latex_affichable = latex_fonction or r"\text{Expression non représentable}"
    with st.container(border=True):
        recap, action = st.columns([6, 1])
        recap.latex(rf"f(x) = {latex_affichable}")
        recap.markdown(
            f"**a** {_nombre_tableau(donnees['a'])} · "
            f"**b** {_nombre_tableau(donnees['b'])} · "
            f"**n** {donnees['n']} · **Méthode** {methode}"
        )
        action.button(
            "Modifier l'équation",
            on_click=_aller_a_equation,
            key=f"modifier-equation-{suffixe}",
        )


def _afficher_etat_sans_calcul(erreur: tuple[str, str] | None, suffixe: str) -> None:
    """Affiche le même état vide ou invalide dans les deux vues de résultats."""
    if erreur is not None:
        st.error(erreur[1])
    st.info(
        "Aucun calcul pour le moment. Renseignez l'équation dans l'onglet 1 puis cliquez sur Calculer."
    )
    st.button(
        "Aller à l'équation",
        on_click=_aller_a_equation,
        key=f"aller-equation-{suffixe}",
    )


def main() -> None:
    """Point d'entrée principal de l'interface IntegraNum."""
    _injecter_styles()
    _initialiser_etat_session()
    st.title("IntegraNum")
    st.markdown(f"**{SOUS_TITRE_APPLICATION}**")
    st.caption(PHRASE_OBJECTIF_APPLICATION)
    onglet = st.radio(
        "Navigation principale",
        options=ONGLETS_APPLICATION,
        horizontal=True,
        label_visibility="collapsed",
        key="onglet_actif",
    )
    message_succes = st.session_state.get("message_succes")
    if message_succes:
        st.success(message_succes)
        st.session_state["message_succes"] = None

    if onglet == ONGLETS_APPLICATION[0]:
        _afficher_formulaire_calcul()
    else:
        donnees = _donnees_calcul_courant()
        if donnees is None:
            _afficher_etat_sans_calcul(
                st.session_state.get("derniere_erreur"), "calcul-resultat"
            )
        else:
            _afficher_barre_recapitulative(donnees, "calcul-resultat")
            if donnees["reference"].avertissement:
                st.warning(donnees["reference"].avertissement)
            _afficher_details_complets(donnees)


if __name__ == "__main__":
    main()
