# Imagen del servicio api (Python Flask)
# Imagen base oficial con version especifica de Python y tamano reducido
FROM python:3.12-slim

# Evita archivos .pyc y muestra los logs de inmediato
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primero las dependencias, para aprovechar la cache de construccion
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Codigo de la API y datos simulados del catalogo
COPY src/ .

# La API se ejecuta con un usuario sin privilegios (no root)
RUN useradd --uid 1000 --no-create-home appuser
USER appuser

# Puerto interno: no se publica al equipo anfitrion
EXPOSE 5000

# Servidor WSGI para produccion con registro de accesos en la salida estandar
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:app"]
