"""Configuration partagée des tests pytest pour IntegraNum."""

import sys
from pathlib import Path

RACINE_PROJET = Path(__file__).resolve().parent.parent
CHEMIN_SRC = RACINE_PROJET / "src"

if str(CHEMIN_SRC) not in sys.path:
    sys.path.insert(0, str(CHEMIN_SRC))
