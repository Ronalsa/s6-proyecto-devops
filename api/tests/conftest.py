"""Configuracion comun de las pruebas de la API."""
import os
import sys
from pathlib import Path

import pytest

# Valor ficticio solo para pruebas: nunca se usa una clave real.
os.environ.setdefault("SECRET_KEY", "clave_ficticia_solo_para_pruebas")

# Permite importar el codigo desde api/src.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from app import crear_app  # noqa: E402


@pytest.fixture
def cliente():
    app = crear_app()
    app.config["TESTING"] = True
    return app.test_client()
