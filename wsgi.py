"""Entry point for running SRMS on a web server (Render, PythonAnywhere, gunicorn).

    gunicorn wsgi:app --workers 1

- Debug mode is off (the server runs the app, not `app.run(debug=True)`).
- Set the SECRET_KEY environment variable to a long random value (render.yaml does this).
- Demo mode is on so the instructor can switch users with one click; set SRMS_DEMO_MODE=0
  to turn it off.
- If the database has no students yet (a new server, or the free plan's disk was wiped),
  the demo data is loaded automatically.
"""
import os

from app import create_app
from models import Student

app = create_app({"DEMO_MODE": os.environ.get("SRMS_DEMO_MODE", "1") != "0"})

with app.app_context():
    if Student.query.count() == 0:
        from seed import load_demo_data
        load_demo_data()
