"""
wsgi.py – Production entry point for Gunicorn / Render / Railway
Run locally with Gunicorn:
    gunicorn wsgi:application --bind 0.0.0.0:5000
"""
from app import app as application

if __name__ == "__main__":
    application.run()
