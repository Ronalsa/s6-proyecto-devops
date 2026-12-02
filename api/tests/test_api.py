"""Pruebas basicas de la API del catalogo de documentos."""
import pytest

from app import crear_app

CAMPOS = {"codigo", "titulo", "categoria", "version", "actualizado", "area", "formato"}


def test_health_responde_ok(cliente):
    respuesta = cliente.get("/health")
    datos = respuesta.get_json()
    assert respuesta.status_code == 200
    assert datos["estado"] == "ok"
    assert datos["servicio"] == "api"
    assert datos["documentos"] > 0


def test_documentos_entrega_el_catalogo(cliente):
    respuesta = cliente.get("/api/documentos")
    datos = respuesta.get_json()
    assert respuesta.status_code == 200
    assert datos["total"] == len(datos["documentos"]) > 0
    for documento in datos["documentos"]:
        assert CAMPOS <= documento.keys()


def test_documentos_filtra_por_categoria(cliente):
    respuesta = cliente.get("/api/documentos?categoria=Normativa")
    datos = respuesta.get_json()
    assert respuesta.status_code == 200
    assert datos["total"] > 0
    assert all(doc["categoria"] == "Normativa" for doc in datos["documentos"])


def test_categoria_inexistente_no_devuelve_documentos(cliente):
    datos = cliente.get("/api/documentos?categoria=Inexistente").get_json()
    assert datos["total"] == 0
    assert datos["documentos"] == []


def test_ruta_inexistente_responde_404(cliente):
    respuesta = cliente.get("/api/no-existe")
    assert respuesta.status_code == 404
    assert respuesta.get_json()["error"] == "Ruta no encontrada"


def test_api_no_inicia_sin_secret_key(monkeypatch):
    monkeypatch.delenv("SECRET_KEY")
    with pytest.raises(KeyError):
        crear_app()
