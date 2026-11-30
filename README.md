# Loopi – CRUD de hábitos con Django

Adaptación del ejemplo del curso `simple-crud-django` (películas) a Loopi (hábitos).
Actualizado a Django 5.2 para que funcione con Python actual.

## Despliegue local

1. Crear entorno virtual: `python -m venv venv`
2. Activarlo: `venv\Scripts\activate` (Windows) o `source venv/bin/activate` (Mac/Linux)
3. Instalar dependencias: `pip install -r requirements.txt`
4. Crear la base de datos: `python manage.py migrate`
5. Crear un administrador: `python manage.py createsuperuser`
6. Correr el servidor: `python manage.py runserver`
7. Entrar a http://127.0.0.1:8000/admin y crear algunas categorías (Salud, Estudio...)
8. Entrar a http://127.0.0.1:8000/, registrarse y crear hábitos

Requiere Python 3.10 o superior y conexión a internet (los estilos se cargan desde una CDN).
