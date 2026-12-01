"""API del catalogo de documentos de consulta (Tarea 6 - DevOps, Set A).

Entrega datos simulados de un catalogo de documentos de una unidad
administrativa. El catalogo no contiene informacion real ni datos personales.

Endpoints:
    GET /health                      Estado del servicio.
    GET /api/documentos              Catalogo completo.
    GET /api/documentos?categoria=X  Documentos de una categoria.
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, request

RUTA_CATALOGO = Path(__file__).parent / "data" / "documentos.json"


def cargar_catalogo(ruta=RUTA_CATALOGO):
    """Lee el catalogo simulado desde el archivo JSON.

    utf-8-sig acepta el archivo con o sin BOM (marca que agrega Windows).
    """
    with open(ruta, encoding="utf-8-sig") as archivo:
        return json.load(archivo)


def crear_app():
    """Crea y configura la aplicacion Flask."""
    app = Flask(__name__)

    # Valor sensible: se lee desde una variable de entorno, nunca desde el codigo.
    # Si no existe, la API no inicia (falla de forma segura).
    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

    # Respuestas JSON con tildes legibles y en el orden definido.
    app.json.ensure_ascii = False
    app.json.sort_keys = False

    catalogo = cargar_catalogo()
    entorno = os.environ.get("APP_ENV", "local")

    @app.get("/health")
    def health():
        return jsonify(
            estado="ok",
            servicio="api",
            entorno=entorno,
            documentos=len(catalogo),
            verificado=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )

    @app.get("/api/documentos")
    def documentos():
        categoria = request.args.get("categoria", "").strip()
        resultado = catalogo
        if categoria:
            resultado = [
                doc for doc in catalogo
                if doc["categoria"].lower() == categoria.lower()
            ]
        return jsonify(
            total=len(resultado),
            categoria=categoria or None,
            categorias=sorted({doc["categoria"] for doc in catalogo}),
            documentos=resultado,
        )

    @app.errorhandler(404)
    def no_encontrado(_error):
        return jsonify(error="Ruta no encontrada"), 404

    return app


app = crear_app()
