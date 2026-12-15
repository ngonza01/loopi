#!/usr/bin/env bash
# Script que Render ejecuta en cada despliegue (Build Command)
# si un comando falla, el despliegue se detiene
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input   # junta los estáticos para WhiteNoise
python manage.py migrate                    # crea o actualiza las tablas en PostgreSQL
python manage.py crear_demo                 # usuario demo/demo1234 para la revisión
