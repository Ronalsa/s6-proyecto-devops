# Imagen del servicio frontend (Nginx)
FROM nginx:alpine

# Interfaz web estatica del catalogo de documentos.
# La configuracion de Nginx se monta desde config/nginx/default.conf (ver compose.yaml).
COPY src/ /usr/share/nginx/html/

EXPOSE 80
