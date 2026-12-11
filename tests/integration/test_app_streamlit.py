"""Tests d'intégration de l'interface Streamlit d'IntegraNum via AppTest."""

from pathlib import Path
import math

import pytest
from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parents[2] / "app.py")


def test_chargement_initial_sans_erreur() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception
    assert len(at.info) == 0
    assert len(at.error) == 0
    assert list(at.radio[0].options) == [
        "1. Équation et paramètres", "2. Calcul et résultat"
    ]
    assert at.radio[0].value == "1. Équation et paramètres"
    assert len(at.get("form")) == 0
    assert len(at.latex) == 1
    assert len(at.sidebar.radio) == 0
    assert all("Historique local" not in item.value for item in at.get("markdown"))
    assert any(select.label == "Exemples rapides" for select in at.selectbox)
    assert any(select.label == "Méthode d'intégration" for select in at.selectbox)


def test_calcul_valide_et_formulaire_epure(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()

    bouton_calcul = next(b for b in at.button if b.label == "Calculer")
    bouton_calcul.click().run()

    assert not at.exception
    assert len(at.error) == 0
    assert any("Calcul terminé" in s.value for s in at.success)
    assert len(at.dataframe) == 1
    assert at.radio[0].value == "2. Calcul et résultat"
    assert not any(b.label == "Réinitialiser" for b in at.button)
    assert len(at.get("download_button")) == 0
    assert len(at.image) == 2
    assert any("I ≈ 0,33333333" in item.value for item in at.markdown)
    assert not any(
        item.label == "Comparer avec les autres méthodes (facultatif)"
        for item in at.get("expander")
    )
    assert not any("Meilleure méthode" in item.value for item in at.markdown)
    resultat = at.session_state["dernier_resultat"]
    ligne = resultat["tableau"][0]
    reference_affichee = f"{resultat['reference'].valeur:.8g}".replace(".", "{,}")
    approximation_affichee = f"{resultat['resultats']['simpson'].valeur:.8g}".replace(".", "{,}")
    assert any(
        f"|{reference_affichee}-{approximation_affichee}|=" in formule.value
        for formule in at.latex
    )
    if ligne.erreur_relative is not None:
        texte_erreur = f"{ligne.erreur_relative:.8g}"
        if "e" in texte_erreur:
            mantisse, exposant = texte_erreur.split("e")
            erreur_relative_affichee = (
                rf"{mantisse.replace('.', '{,}')}\times 10^{{{int(exposant)}}}"
            )
        else:
            erreur_relative_affichee = texte_erreur.replace(".", "{,}")
        assert any(erreur_relative_affichee in formule.value for formule in at.latex)


@pytest.mark.parametrize("expression", ["x^2", "x²", "x**2"])
def test_puissances_saisies_equivalentes_et_rendu_sans_double_etoile(
    tmp_path: Path, monkeypatch, expression: str
) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=30).run()
    at.text_input[0].set_value(expression)
    _calculer(at)

    assert not at.exception
    assert not at.error
    assert at.session_state["dernier_resultat"]["resultats"]["simpson"].valeur == pytest.approx(1 / 3)
    assert any(r"f(x) = x^{2}" in formule.value for formule in at.latex)
    assert all("x**2" not in item.value for item in at.markdown)


def test_onglet_vide_avant_calcul_et_bouton_de_navigation(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20).run()
    _ouvrir_onglet(at, "2. Calcul et résultat")

    assert any(
        "Aucun calcul pour le moment. Renseignez l'équation dans l'onglet 1 puis cliquez sur Calculer"
        in info.value for info in at.info
    )
    next(button for button in at.button if button.label == "Aller à l'équation").click().run()
    assert at.radio[0].value == "1. Équation et paramètres"


def test_saisie_reference_nulle(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()

    at.text_input[0].set_value("x**3-x")
    at.number_input[0].set_value(-1.0)
    at.number_input[1].set_value(1.0)
    at.number_input[2].set_value(10)
    bouton_calcul = next(b for b in at.button if b.label == "Calculer")
    bouton_calcul.click().run()

    assert not at.exception
    assert len(at.error) == 0
    assert any("Calcul terminé" in s.value for s in at.success)
    assert any("Erreur relative : Non définie" in item.value for item in at.caption)


def test_saisie_compacte_methode_unique_et_aide(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20).run()
    assert at.text_input[0].value == "x^2"
    assert any(select.label == "Exemples rapides" for select in at.selectbox)
    methode = next(select for select in at.selectbox if select.label == "Méthode d'intégration")
    assert len(methode.options) == 5
    assert methode.value == "simpson"
    assert at.checkbox[0].label == "Comparer avec les autres méthodes"
    assert at.checkbox[0].value is False
    assert all("Historique local" not in element.value for element in at.markdown)
    assert all(button.label not in {"Charger ce calcul", "Vider l'historique local"} for button in at.button)
    assert [element.label for element in at.number_input] == [
        "Borne inférieure a", "Borne supérieure b", "Subdivisions n"
    ]
    assert [element.step for element in at.number_input] == [1.0, 1.0, 1.0]
    assert any("Aide : comment écrire l'équation" in item.label for item in at.get("expander"))


def test_apercu_latex_reagit_aux_bornes_et_subdivisions(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20).run()
    assert r"I=\int_{0}^{1}" in at.latex[0].value
    assert any("n = 10" in item.value for item in at.caption)

    at.number_input[0].set_value(-1.0).run()
    assert r"I=\int_{-1}^{1}" in at.latex[0].value
    at.number_input[1].set_value(2.0).run()
    assert r"I=\int_{-1}^{2}" in at.latex[0].value
    at.number_input[2].set_value(12).run()
    assert any("n = 12" in item.value for item in at.caption)
    at.text_input[0].set_value("cos(x)").run()
    assert r"\cos" in at.latex[0].value


def test_exemple_rapide_remplit_expression_bornes_et_n(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20).run()
    exemple = next(item for item in at.selectbox if item.label == "Exemples rapides")
    exemple.select("Sinus : sin(x) sur [0, pi]").run()

    assert at.text_input[0].value == "sin(x)"
    assert at.number_input[0].value == 0.0
    assert at.number_input[1].value == pytest.approx(math.pi)
    assert at.number_input[2].value == 10
    assert r"\sin" in at.latex[0].value


def test_simpson_impair_avertit_des_la_saisie(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20).run()
    at.number_input[2].set_value(5).run()

    assert not at.exception
    assert any("n doit être pair" in item.value for item in at.warning)


@pytest.mark.parametrize(
    ("expression", "a", "b", "n", "reference"),
    [("x^2", 0.0, 1.0, 10, 1 / 3), ("ln(x)", 1.0, 2.0, 10, 2 * math.log(2) - 1)],
)
def test_alias_saisie_xor_et_ln_dans_application(
    tmp_path: Path, monkeypatch, expression: str, a: float, b: float, n: int, reference: float
) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=30).run()
    at.text_input[0].set_value(expression)
    at.number_input[0].set_value(a)
    at.number_input[1].set_value(b)
    at.number_input[2].set_value(n)
    _calculer(at)

    assert not at.exception
    assert not at.error
    assert at.session_state["dernier_resultat"]["reference"].valeur == pytest.approx(reference)


def test_sinus_sur_zero_pi_jusqu_au_resultat(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=30).run()
    at.text_input[0].set_value("sin(x)")
    at.number_input[1].set_value(math.pi)
    _calculer(at)

    assert not at.exception
    assert not at.error
    assert at.session_state["dernier_resultat"]["reference"].valeur == pytest.approx(2.0)
    assert any(r"\sin" in formule.value for formule in at.latex)


def test_2x_affiche_une_erreur_sous_le_champ_sans_calcul(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20).run()
    at.text_input[0].set_value("2x").run()

    assert not at.exception
    assert any("2*x, pas 2x" in element.value for element in at.error)
    assert at.session_state["dernier_resultat"] is None


@pytest.mark.parametrize(
    "cle_methode",
    ["rectangles_gauche", "rectangles_droite", "rectangles_milieu", "trapezes", "simpson"],
)
def test_etapes_ne_presentent_que_la_methode_choisie(
    tmp_path: Path, monkeypatch, cle_methode: str
) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20).run()
    methode = next(select for select in at.selectbox if select.label == "Méthode d'intégration")
    methode.select(cle_methode).run()
    _calculer(at)

    assert not at.exception
    assert list(at.session_state["dernier_resultat"]["resultats"]) == [cle_methode]
    assert len(at.selectbox) == 0
    assert not any("Comparer avec les autres méthodes" in item.value for item in at.markdown)
    nom_methode = at.session_state["dernier_resultat"]["resultats"][cle_methode].nom
    assert any(nom_methode in item.value for item in at.markdown)


def test_points_milieu_affiches_avec_leur_notation_et_valeurs_moteur(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=30).run()
    methode = next(select for select in at.selectbox if select.label == "Méthode d'intégration")
    methode.select("rectangles_milieu").run()
    _calculer(at)

    tableau = next(df.value for df in at.dataframe if "mᵢ" in df.value.columns)
    assert list(tableau.columns) == ["i", "mᵢ", "f(mᵢ)"]
    assert tableau.iloc[0]["mᵢ"] == "0,05"
    assert tableau.iloc[0]["f(mᵢ)"] == "0,0025"
    assert any(r"m_i = a+\left(i+\frac{1}{2}\right)h" in item.value for item in at.latex)


def test_erreur_simpson_n_impair_puis_reprise(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()

    # Un résultat antérieur ne doit pas rester présenté comme résultat du nouvel essai.
    bouton_calcul = next(b for b in at.button if b.label == "Calculer")
    bouton_calcul.click().run()
    assert not at.exception
    assert any("Calcul terminé" in s.value for s in at.success)

    _modifier_equation(at)
    at.number_input[2].set_value(5)
    bouton_calcul = next(b for b in at.button if b.label == "Calculer")
    bouton_calcul.click().run()

    assert not at.exception
    assert len(at.error) == 1
    assert "Simpson nécessite un nombre pair" in at.error[0].value
    assert len(at.success) == 0
    assert at.radio[0].value == "1. Équation et paramètres"
    _ouvrir_onglet(at, "2. Calcul et résultat")
    assert any("Aucun calcul pour le moment" in info.value for info in at.info)
    assert any("Simpson nécessite un nombre pair" in error.value for error in at.error)
    next(button for button in at.button if button.label == "Aller à l'équation").click().run()
    # Aucun tableau ne doit laisser croire que le calcul précédent reste courant.
    assert all("Statut" not in tableau.value.columns for tableau in at.dataframe)

    at.number_input[2].set_value(6)
    bouton_calcul = next(b for b in at.button if b.label == "Calculer")
    bouton_calcul.click().run()

    assert not at.exception
    assert len(at.error) == 0
    assert any("Calcul terminé" in s.value for s in at.success)


def test_erreur_bornes_et_methode_unique_obligatoire(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()

    # Bornes a >= b
    at.number_input[0].set_value(2.0)
    at.number_input[1].set_value(1.0)
    bouton_calcul = next(b for b in at.button if b.label == "Calculer")
    bouton_calcul.click().run()

    assert not at.exception
    assert len(at.error) == 1
    assert "strictement inférieure" in at.error[0].value

    # Rétablir les bornes : le sélecteur garantit qu'une méthode est toujours choisie.
    at.number_input[0].set_value(0.0)
    at.number_input[1].set_value(1.0)
    assert any(select.label == "Méthode d'intégration" for select in at.selectbox)


def test_expression_dangereuse_affichee_proprement(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()

    at.text_input[0].set_value("__import__('os').system('ls')")
    bouton_calcul = next(b for b in at.button if b.label == "Calculer")
    bouton_calcul.click().run()

    assert not at.exception
    assert len(at.error) == 1
    assert "non autorisé" in at.error[0].value.lower()


def test_calcul_grand_n_100000_dans_interface(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    at.number_input[2].set_value(100_000)
    bouton_calcul = next(b for b in at.button if b.label == "Calculer")
    bouton_calcul.click().run()

    assert not at.exception
    assert len(at.error) == 0
    assert any("Calcul terminé" in s.value for s in at.success)


def _calculer(at: AppTest) -> None:
    _ouvrir_onglet(at, "1. Équation et paramètres")
    bouton = next(b for b in at.button if b.label == "Calculer")
    bouton.click().run()


def _ouvrir_onglet(at: AppTest, label: str) -> None:
    navigation = at.radio[0]
    if navigation.value != label:
        navigation.set_value(label).run()


def _modifier_equation(at: AppTest) -> None:
    bouton = next(b for b in at.button if b.label == "Modifier l'équation")
    bouton.click().run()


def test_navigation_et_vue_detaillee_affichent_les_donnees_moteur(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=30).run()
    _calculer(at)
    assert not at.exception
    assert at.radio[0].value == "2. Calcul et résultat"
    assert any("Étape 2 — Intégrale à calculer" in h.value for h in at.subheader)
    assert any("Étape 4 — Points de calcul" in h.value for h in at.subheader)
    assert any("Étape 5 — Calcul numérique" in h.value for h in at.subheader)
    assert any("Étape 7 — Courbe" in h.value for h in at.subheader)
    assert len(at.image) == 2  # courbe de f et approximation de la méthode
    assert any("x^{2}" in element.value for element in at.latex)
    assert any(r"I=\int_{0}^{1}" in element.value for element in at.latex)
    assert any(r"0\right)^{2}" in element.value for element in at.latex)
    assert any("4\\left(" in element.value and r"0{,}1\right)^{2}" in element.value for element in at.latex)
    table_points = next(df.value for df in at.dataframe if "xᵢ" in df.value.columns)
    assert list(table_points.columns) == ["i", "xᵢ", "f(xᵢ)"]
    assert table_points.iloc[0]["i"] == 0


def test_recalcul_depuis_details_actualise_equation_bornes_et_resultats(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=30).run()
    _calculer(at)
    _modifier_equation(at)
    at.text_input[0].set_value("2*x+1")
    at.number_input[0].set_value(0.0)
    at.number_input[1].set_value(2.0)
    at.number_input[2].set_value(8)
    at.checkbox[0].set_value(True)
    _calculer(at)
    assert not at.exception
    assert len(at.error) == 0
    assert any("2 \\cdot x + 1" in element.value for element in at.latex)
    assert any(r"b=2" in element.value for element in at.latex)
    df_comparatif = next(df.value for df in at.dataframe if "Valeur approchée" in df.value.columns)
    valeurs = dict(zip(df_comparatif["Méthode"], df_comparatif["Valeur approchée"]))
    assert valeurs["Rectangles à gauche"] == "5,5"
    assert valeurs["Rectangles à droite"] == "6,5"
    assert valeurs["Trapèzes"] == "6"
    assert valeurs["Simpson"] == "6"


def test_comparaison_facultative_absente_puis_completee_sur_demande(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=40).run()
    assert all(
        item.label != "Comparer avec les autres méthodes (facultatif)"
        for item in at.get("expander")
    )
    at.checkbox[0].set_value(True)
    _calculer(at)

    assert not at.exception
    assert set(at.session_state["dernier_resultat"]["resultats"]) == {
        "rectangles_gauche", "rectangles_droite", "rectangles_milieu", "trapezes", "simpson"
    }
    assert any(
        item.label == "Comparer avec les autres méthodes (facultatif)"
        for item in at.get("expander")
    )
    assert len(at.get("download_button")) >= 3


def test_erreur_apres_modification_preserve_ancien_calcul_comme_ancien(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=30).run()
    _calculer(at)
    _modifier_equation(at)
    at.text_input[0].set_value("sqrt(x)")
    at.number_input[0].set_value(-1.0)
    _calculer(at)

    assert not at.exception
    assert any("Domaine invalide pour sqrt" in element.value for element in at.error)
    assert at.radio[0].value == "1. Équation et paramètres"
    assert at.session_state["dernier_resultat"]["expression"] == "x^2"
    assert all("Calcul terminé" not in element.value for element in at.success)
    _ouvrir_onglet(at, "2. Calcul et résultat")
    assert any("Aucun calcul pour le moment" in element.value for element in at.info)
    assert all("x^{2}" not in element.value for element in at.latex)


def test_calcul_interface_ne_cree_pas_d_historique_sqlite(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=30).run()
    _calculer(at)
    _ouvrir_onglet(at, "1. Équation et paramètres")
    assert not at.exception
    assert at.radio[0].value == "1. Équation et paramètres"
    assert all("Historique local" not in element.value for element in at.markdown)
    assert all(button.label != "Charger ce calcul" for button in at.button)
    assert not (tmp_path / "integranum_historique.db").exists()


def test_en_tete_et_titre_parametres_conformes_au_cahier_des_charges() -> None:
    """§7.4 : nom, sous-titre, phrase d'objectif et titre « Paramètres du calcul »."""
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception
    assert at.title[0].value == "IntegraNum"
    assert any(
        "Calcul et visualisation d'intégrales définies" in item.value for item in at.markdown
    )
    assert any("valeur de référence" in item.value for item in at.caption)
    assert any(h.value == "Paramètres du calcul" for h in at.subheader)


def test_indicateur_de_chargement_pendant_le_calcul(tmp_path: Path, monkeypatch) -> None:
    """§7.6 : un indicateur de chargement entoure le calcul lancé par « Calculer »."""
    import contextlib

    import streamlit

    messages: list[str] = []
    spinner_original = streamlit.spinner

    @contextlib.contextmanager
    def spinner_espion(texte: str = "", *args, **kwargs):
        messages.append(texte)
        with spinner_original(texte, *args, **kwargs):
            yield

    monkeypatch.setattr(streamlit, "spinner", spinner_espion)
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert messages == []
    next(b for b in at.button if b.label == "Calculer").click().run()

    assert not at.exception
    assert messages == ["Calcul en cours…"]
    assert any("Calcul terminé" in s.value for s in at.success)


def test_graphiques_affiches_avec_largeur_limitee(tmp_path: Path, monkeypatch) -> None:
    """Les graphiques sont centrés et limités à 720 px au lieu de toute la largeur."""
    import streamlit

    largeurs: list[object] = []
    image_originale = streamlit.image
    alignements: list[str] = []
    container_original = streamlit.container

    def container_espion(*args, **kwargs):
        alignements.append(kwargs.get("horizontal_alignment", "left"))
        return container_original(*args, **kwargs)

    def image_espion(*args, **kwargs):
        largeurs.append(kwargs.get("width"))
        return image_originale(*args, **kwargs)

    monkeypatch.setattr(streamlit, "image", image_espion)
    monkeypatch.setattr(streamlit, "container", container_espion)
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    at.checkbox[0].check()
    next(b for b in at.button if b.label == "Calculer").click().run()

    assert not at.exception
    assert len(largeurs) >= 2
    assert all(largeur == 720 for largeur in largeurs)
    assert alignements.count("center") == len(largeurs)
