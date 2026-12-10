"""Vérification du contenu CSV proposé par l'interface Streamlit."""

from integranum.erreurs import construire_tableau_comparatif
from integranum.fonctions import compiler_expression
from integranum.methodes import simpson
from integranum.reference import calculer_reference

from app import _generer_csv_resultats


def test_export_csv_contient_reference_et_resultat_calcule() -> None:
    fonction = compiler_expression("x**2")
    reference = calculer_reference(fonction, 0.0, 1.0)
    resultat = simpson(fonction, 0.0, 1.0, 2)
    tableau = construire_tableau_comparatif({"simpson": resultat}, reference.valeur)

    donnees = {
        "expression": "x**2",
        "a": 0.0,
        "b": 1.0,
        "n": 2,
        "h": 0.5,
        "reference": reference,
        "tableau": tableau,
    }

    export = _generer_csv_resultats(donnees)
    texte = export.decode("utf-8-sig")

    assert export.startswith(b"\xef\xbb\xbf")
    assert "Fonction;x^2" in texte
    assert "x**2" not in texte
    assert "Valeur de référence (SciPy quad)" in texte
    assert "Méthode;Approximation;Erreur absolue;Erreur relative;Statut" in texte
    assert "Simpson;0.333333333333" in texte
