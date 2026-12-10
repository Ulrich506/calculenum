"""Tests unitaires de l'historique local SQLite (historique.py)."""

from pathlib import Path
import sqlite3

import pytest

from integranum.historique import enregistrer_calcul, lire_historique, vider_historique


def test_historique_enregistrement_lecture_et_suppression(tmp_path: Path) -> None:
    db_path = tmp_path / "test_histo.db"
    assert lire_historique(chemin_db=db_path) == []

    enregistrer_calcul(
        expression="x**2",
        a=0.0,
        b=1.0,
        n=10,
        reference=1.0 / 3.0,
        meilleure_methode="Simpson",
        meilleure_approximation=1.0 / 3.0,
        erreur_absolue=0.0,
        methodes_resume=[{"methode": "Simpson", "approximation": 1.0 / 3.0, "erreur_absolue": 0.0}],
        chemin_db=db_path,
    )

    entrees = lire_historique(chemin_db=db_path)
    assert len(entrees) == 1
    assert entrees[0].expression == "x**2"
    assert entrees[0].meilleure_methode == "Simpson"

    vider_historique(chemin_db=db_path)
    assert lire_historique(chemin_db=db_path) == []


def test_erreurs_sqlite_propagees_sur_chemin_invalide(tmp_path: Path) -> None:
    """Les erreurs SQLite sont propagées pour que l'interface puisse les signaler."""
    chemin_invalide = tmp_path / "repertoire.db"
    chemin_invalide.mkdir()

    with pytest.raises(sqlite3.OperationalError):
        lire_historique(chemin_db=chemin_invalide)

    with pytest.raises(sqlite3.OperationalError):
        enregistrer_calcul(
            expression="x",
            a=0.0,
            b=1.0,
            n=2,
            reference=0.5,
            meilleure_methode="Simpson",
            meilleure_approximation=0.5,
            erreur_absolue=0.0,
            methodes_resume=[],
            chemin_db=chemin_invalide,
        )
