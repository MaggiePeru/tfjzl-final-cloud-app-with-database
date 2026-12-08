# Online Course — plataforma de cursos con exámenes (Django)

[![CI](https://github.com/MaggiePeru/tfjzl-final-cloud-app-with-database/actions/workflows/ci.yml/badge.svg)](https://github.com/MaggiePeru/tfjzl-final-cloud-app-with-database/actions)
![Django](https://img.shields.io/badge/Django-4.2-green)

Aplicación **Django** de cursos en línea: registro e inicio de sesión, lista de cursos, matrícula y **evaluación con preguntas de opción múltiple** que calcula la nota automáticamente. Proyecto final del curso *Developing Cloud Apps / Django* de **IBM Full Stack Software Developer** (Coursera).

El proyecto parte de una aplicación base entregada por el curso (`onlinecourse`, registro, login y lista de cursos). **Mi parte** fue la función de evaluación: modelos `Question`, `Choice` y `Submission`, la vista de envío del examen, el cálculo del puntaje y la página de resultados.

> **English summary:** Django online-course app. My contribution on top of IBM's starter: exam models (Question/Choice/Submission), the submit view (login-required, POST-only, enrollment check), scoring logic and results page. Settings read secrets from environment variables, and 17 tests run in CI.

## Qué demuestra

- Modelado relacional con Django ORM (cursos, lecciones, matrículas, preguntas, opciones, envíos).
- Vistas protegidas (`login_required`, `require_POST`) y validación de datos recibidos.
- Lógica de calificación: una pregunta solo suma si se marcan **todas** las opciones correctas y **ninguna** incorrecta.
- Configuración segura con variables de entorno.
- 17 pruebas automáticas, `flake8` y CI en GitHub Actions.

## Cómo ejecutarlo

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Entra a `/admin` para crear cursos, preguntas y opciones; el examen aparece en el detalle del curso para los usuarios matriculados.

## Pruebas

```bash
python manage.py test
```

## Variables de entorno

Ver `.env.example`. `DJANGO_SECRET_KEY` es obligatoria cuando `DJANGO_DEBUG=False`.

## Diagrama ER

![Diagrama ER](https://github.com/ibm-developer-skills-network/final-cloud-app-with-database/blob/master/static/media/course_images/onlinecourse_app_er.png)

## Notas

- `manifest.yml` es la plantilla de despliegue en Cloud Foundry usada en el curso; el host debe reemplazarse.
- Base de datos por defecto: SQLite.

## Autora

Madeleine — [@MaggiePeru](https://github.com/MaggiePeru)
