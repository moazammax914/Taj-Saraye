import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import Category, DiningTable, MenuItem, User  # noqa: E402
from config import TestConfig  # noqa: E402


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.drop_all()
        db.create_all()
        for name, email, role in [("Admin A", "admin@example.com", "admin"),
                                  ("Staff S", "staff@example.com", "staff"),
                                  ("Cust C", "cust@example.com", "customer"),
                                  ("Cust D", "other@example.com", "customer")]:
            u = User(name=name, email=email, role=role)
            u.set_password("Passw0rd123")
            db.session.add(u)
        cat = Category(name="Mains", display_order=1)
        cat.items.append(MenuItem(name="Lamb Shank", description="Slow braised lamb", price_pence=2450))
        cat.items.append(MenuItem(name="Veg Curry", description="Aubergine curry", price_pence=1590,
                                  is_vegetarian=True, is_vegan=True, is_gluten_free=True))
        cat.items.append(MenuItem(name="Sold Out Dish", description="Gone", price_pence=1000, is_available=False))
        db.session.add(cat)
        db.session.add(DiningTable(number=1, seats=2))
        db.session.add(DiningTable(number=2, seats=4))
        db.session.commit()
    # Do not yield inside an app context: Flask-Login caches the user on `g`,
    # which would leak between requests made by different test clients.
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, email="cust@example.com", password="Passw0rd123"):
    return client.post("/auth/login", data={"email": email, "password": password}, follow_redirects=True)


@pytest.fixture()
def as_customer(client):
    login(client, "cust@example.com")
    return client


@pytest.fixture()
def as_staff(client):
    login(client, "staff@example.com")
    return client


@pytest.fixture()
def as_admin(client):
    login(client, "admin@example.com")
    return client
