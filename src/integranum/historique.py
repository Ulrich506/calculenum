"""Gestion facultative de l'historique local des calculs via SQLite."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

CHEMIN_HISTORIQUE_DEFAUT = Path("integranum_historique.db")


@dataclass(frozen=True)
class EntreeHistorique:
    """Représente un calcul enregistré dans l'historique local."""

    id: int
    horodatage: str
    expression: str
    a: float
    b: float
    n: int
    reference: float
    meilleure_methode: str
    meilleure_approximation: float
    erreur_absolue: float
    methodes_json: str


def initialiser_base(chemin_db: Path = CHEMIN_HISTORIQUE_DEFAUT) -> None:
    """Crée la table d'historique si elle n'existe pas encore."""
    with sqlite3.connect(chemin_db) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS historique_calculs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                horodatage TEXT NOT NULL,
                expression TEXT NOT NULL,
                a REAL NOT NULL,
                b REAL NOT NULL,
                n INTEGER NOT NULL,
                reference REAL NOT NULL,
                meilleure_methode TEXT NOT NULL,
                meilleure_approximation REAL NOT NULL,
                erreur_absolue REAL NOT NULL,
                methodes_json TEXT NOT NULL
            )
            """
        )
        conn.commit()


def enregistrer_calcul(
    expression: str,
    a: float,
    b: float,
    n: int,
    reference: float,
    meilleure_methode: str,
    meilleure_approximation: float,
    erreur_absolue: float,
    methodes_resume: list[dict[str, object]],
    chemin_db: Path = CHEMIN_HISTORIQUE_DEFAUT,
) -> None:
    """Enregistre un calcul valide dans la base SQLite locale."""
    initialiser_base(chemin_db)
    horodatage = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(chemin_db) as conn:
        conn.execute(
            """
            INSERT INTO historique_calculs (
                horodatage, expression, a, b, n, reference,
                meilleure_methode, meilleure_approximation, erreur_absolue, methodes_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                horodatage,
                expression,
                float(a),
                float(b),
                int(n),
                float(reference),
                meilleure_methode,
                float(meilleure_approximation),
                float(erreur_absolue),
                json.dumps(methodes_resume, ensure_ascii=False),
            ),
        )
        conn.commit()


def lire_historique(
    limite: int = 15,
    chemin_db: Path = CHEMIN_HISTORIQUE_DEFAUT,
) -> list[EntreeHistorique]:
    """Lit les derniers calculs enregistrés, du plus récent au plus ancien."""
    if not chemin_db.exists():
        return []
    initialiser_base(chemin_db)
    with sqlite3.connect(chemin_db) as conn:
        curseur = conn.execute(
            """
            SELECT id, horodatage, expression, a, b, n, reference,
                   meilleure_methode, meilleure_approximation, erreur_absolue, methodes_json
            FROM historique_calculs
            ORDER BY id DESC
            LIMIT ?
            """,
            (int(limite),),
        )
        lignes = curseur.fetchall()

    return [
        EntreeHistorique(
            id=row[0],
            horodatage=row[1],
            expression=row[2],
            a=row[3],
            b=row[4],
            n=row[5],
            reference=row[6],
            meilleure_methode=row[7],
            meilleure_approximation=row[8],
            erreur_absolue=row[9],
            methodes_json=row[10],
        )
        for row in lignes
    ]


def vider_historique(chemin_db: Path = CHEMIN_HISTORIQUE_DEFAUT) -> None:
    """Supprime toutes les entrées de l'historique local."""
    if not chemin_db.exists():
        return
    initialiser_base(chemin_db)
    with sqlite3.connect(chemin_db) as conn:
        conn.execute("DELETE FROM historique_calculs")
        conn.commit()
