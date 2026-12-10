"""Tests du rendu LaTeX pédagogique sans interprétation de code utilisateur."""

from integranum.presentation import (
    expression_vers_latex,
    expression_vers_texte_lisible,
    fonctions_utilisees,
)


def test_rendu_latex_polynome_et_multiplication() -> None:
    assert expression_vers_latex("x**2 + 2*x + 1") == r"x^{2} + 2 \cdot x + 1"


def test_rendu_latex_accepte_caret_et_alias_ln() -> None:
    assert expression_vers_latex("x^2 + ln(x)") == r"x^{2} + \log\left(x\right)"


def test_rendu_latex_accepte_exposants_unicode_et_sequences() -> None:
    assert expression_vers_latex("x²") == r"x^{2}"
    assert expression_vers_latex("x¹⁰") == r"x^{10}"


def test_exposants_unicode_sont_lisibles_en_texte() -> None:
    assert expression_vers_texte_lisible("x² + x¹⁰") == "x^2 + x^10"


def test_rendu_latex_fonctions_et_constante_pi() -> None:
    assert expression_vers_latex("sin(x) + sqrt(pi)") == r"\sin\left(x\right) + \sqrt{\pi}"


def test_rendu_latex_preserve_les_parentheses_significatives() -> None:
    assert expression_vers_latex("x - (x - 1)") == r"x - \left(x - 1\right)"
    assert expression_vers_latex("(-x)**2") == r"\left(-x\right)^{2}"


def test_expression_interdite_n_est_pas_rendue() -> None:
    assert expression_vers_latex("__import__('os').system('id')") is None


def test_syntaxe_inconnue_reste_sans_formule() -> None:
    assert expression_vers_latex("x +") is None


def test_liste_les_fonctions_mathematiques_utilisees() -> None:
    assert fonctions_utilisees("sin(x) + log(x)") == ("log", "sin")
    assert fonctions_utilisees("ln(x)") == ("log",)
