"""WSGI entry point: `gunicorn wsgi:app` (also used by hosting platforms)."""
from app import create_app
from app.seed import seed_database

app = create_app()

# Seed demo data on first start when explicitly requested (handy on free hosts with no shell).
import os

if os.environ.get("AUTO_SEED") == "1":
    with app.app_context():
        seed_database()

if __name__ == "__main__":
    app.run(debug=True)
