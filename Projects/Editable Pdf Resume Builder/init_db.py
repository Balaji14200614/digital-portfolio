"""Initialise the database:  python init_db.py [--demo]"""
import sys

from app import create_app
from app.extensions import db


def main():
    app = create_app()
    with app.app_context():
        db.create_all()
        print("Database tables created.")
        if "--demo" in sys.argv:
            from app.services.seed import seed_demo
            print(seed_demo())


if __name__ == "__main__":
    main()
