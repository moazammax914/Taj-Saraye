"""Database models (SQLAlchemy ORM).

Money is stored as integer pence to avoid floating point rounding errors.
"""
import re
from datetime import datetime, timedelta, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager

def utcnow():
    """Naive UTC timestamp (SQLite stores naive datetimes)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


ROLE_CUSTOMER = "customer"
ROLE_STAFF = "staff"
ROLE_ADMIN = "admin"
ROLES = (ROLE_CUSTOMER, ROLE_STAFF, ROLE_ADMIN)

ORDER_STATUSES = ("placed", "preparing", "ready", "completed", "cancelled")
RESERVATION_STATUSES = ("pending", "confirmed", "completed", "cancelled", "no_show")
ACTIVE_RESERVATION_STATUSES = ("pending", "confirmed")


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(30))
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_CUSTOMER)
    is_active_account = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    orders = db.relationship("Order", back_populates="user", lazy="dynamic")
    reservations = db.relationship("Reservation", back_populates="user", lazy="dynamic")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_active(self):  # Flask-Login hook: disabled accounts cannot log in
        return self.is_active_account

    @property
    def is_staff(self) -> bool:
        return self.role in (ROLE_STAFF, ROLE_ADMIN)

    @property
    def is_admin(self) -> bool:
        return self.role == ROLE_ADMIN


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)
    display_order = db.Column(db.Integer, nullable=False, default=0)

    items = db.relationship(
        "MenuItem", back_populates="category", order_by="MenuItem.name", cascade="all, delete-orphan"
    )

    @property
    def slug(self) -> str:
        """URL-friendly name, e.g. "Kids' Menu" becomes "kids-menu"."""
        return re.sub(r"[^a-z0-9]+", "-", self.name.lower()).strip("-")


class MenuItem(db.Model):
    __tablename__ = "menu_items"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(400), nullable=False, default="")
    price_pence = db.Column(db.Integer, nullable=False)
    is_vegetarian = db.Column(db.Boolean, nullable=False, default=False)
    is_vegan = db.Column(db.Boolean, nullable=False, default=False)
    is_gluten_free = db.Column(db.Boolean, nullable=False, default=False)
    is_available = db.Column(db.Boolean, nullable=False, default=True)

    category = db.relationship("Category", back_populates="items")

    @property
    def price(self) -> float:
        return self.price_pence / 100


class DiningTable(db.Model):
    __tablename__ = "dining_tables"

    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, unique=True, nullable=False)
    seats = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    reservations = db.relationship("Reservation", back_populates="table")


class Reservation(db.Model):
    __tablename__ = "reservations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    table_id = db.Column(db.Integer, db.ForeignKey("dining_tables.id"))
    guest_name = db.Column(db.String(80), nullable=False)
    guest_email = db.Column(db.String(120), nullable=False)
    guest_phone = db.Column(db.String(30), nullable=False)
    party_size = db.Column(db.Integer, nullable=False)
    starts_at = db.Column(db.DateTime, nullable=False, index=True)
    notes = db.Column(db.String(300))
    status = db.Column(db.String(20), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="reservations")
    table = db.relationship("DiningTable", back_populates="reservations")

    @property
    def ends_at(self):
        from flask import current_app

        return self.starts_at + timedelta(minutes=current_app.config["RESERVATION_MINUTES"])


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    order_type = db.Column(db.String(20), nullable=False, default="pickup")  # pickup | dine_in
    table_number = db.Column(db.Integer)
    status = db.Column(db.String(20), nullable=False, default="placed")
    notes = db.Column(db.String(300))
    total_pence = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)

    user = db.relationship("User", back_populates="orders")
    lines = db.relationship("OrderLine", back_populates="order", cascade="all, delete-orphan")

    @property
    def total(self) -> float:
        return self.total_pence / 100


class OrderLine(db.Model):
    __tablename__ = "order_lines"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey("menu_items.id"))
    item_name = db.Column(db.String(100), nullable=False)  # snapshot at time of order
    unit_price_pence = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)

    order = db.relationship("Order", back_populates="lines")

    @property
    def line_total_pence(self) -> int:
        return self.unit_price_pence * self.quantity


class ContactMessage(db.Model):
    __tablename__ = "contact_messages"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))
    subject = db.Column(db.String(60), nullable=False)
    message = db.Column(db.String(1000), nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)
