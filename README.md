# Sirvidia

The portfolio website is in `Frontend/` and is served by the Flask application
in `app.py`.

## Deploy to Render

Render is configured by `render.yaml`. Create a Blueprint from this repository
or configure a Python web service with:

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`

The service serves the portfolio at `/` and its CSS and JavaScript from
`Frontend/`.
