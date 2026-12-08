"""Business logic kept out of the route handlers so it can be unit tested."""
from datetime import date, datetime, timedelta

from flask import current_app, session
from sqlalchemy import and_

from .extensions import db
from .models import (
    ACTIVE_RESERVATION_STATUSES,
    DiningTable,
    MenuItem,
    Order,
    OrderLine,
    Reservation,
)

# --------------------------------------------------------------------------- #
# Reservations
# --------------------------------------------------------------------------- #


def _overlapping_table_ids(start: datetime, ignore_id=None):
    """Table ids already booked for a window overlapping [start, start+duration)."""
    minutes = current_app.config["RESERVATION_MINUTES"]
    end = start + timedelta(minutes=minutes)
    window_start = start - timedelta(minutes=minutes)
    q = db.session.query(Reservation.table_id).filter(
        Reservation.status.in_(ACTIVE_RESERVATION_STATUSES),
        Reservation.table_id.isnot(None),
        and_(Reservation.starts_at > window_start, Reservation.starts_at < end),
    )
    if ignore_id:
        q = q.filter(Reservation.id != ignore_id)
    return {row[0] for row in q}


def find_free_table(start: datetime, party_size: int, ignore_id=None):
    """Smallest active table that fits the party and is free at ``start``."""
    busy = _overlapping_table_ids(start, ignore_id)
    q = DiningTable.query.filter(
        DiningTable.is_active.is_(True), DiningTable.seats >= party_size
    ).order_by(DiningTable.seats, DiningTable.number)
    for table in q:
        if table.id not in busy:
            return table
    return None


def available_slots(day: date, party_size: int):
    """Return the list of HH:MM slots on ``day`` that still have a suitable table."""
    now = datetime.now()
    slots = []
    for label in current_app.config["OPENING_SLOTS"]:
        hh, mm = map(int, label.split(":"))
        start = datetime(day.year, day.month, day.day, hh, mm)
        if start <= now + timedelta(minutes=30):
            continue
        if find_free_table(start, party_size):
            slots.append(label)
    return slots


def validate_booking_window(day: date):
    """Return an error string if ``day`` is outside the bookable window."""
    today = date.today()
    if day < today:
        return "Please choose a date in the future."
    if day > today + timedelta(days=current_app.config["MAX_ADVANCE_DAYS"]):
        return f"Bookings open up to {current_app.config['MAX_ADVANCE_DAYS']} days ahead."
    return None


# --------------------------------------------------------------------------- #
# Cart (stored in the signed session cookie as {item_id: quantity})
# --------------------------------------------------------------------------- #


def get_cart() -> dict:
    return {int(k): int(v) for k, v in session.get("cart", {}).items()}


def save_cart(cart: dict) -> None:
    session["cart"] = {str(k): v for k, v in cart.items() if v > 0}
    session.modified = True


def cart_count() -> int:
    return sum(get_cart().values())


def cart_details():
    """Return (rows, total_pence) with current prices; drops unavailable items."""
    cart = get_cart()
    rows, total = [], 0
    if not cart:
        return rows, total
    items = {
        i.id: i for i in MenuItem.query.filter(MenuItem.id.in_(cart.keys())).all()
    }
    cleaned = {}
    for item_id, qty in cart.items():
        item = items.get(item_id)
        if not item or not item.is_available:
            continue
        cleaned[item_id] = qty
        line = item.price_pence * qty
        total += line
        rows.append({"item": item, "quantity": qty, "line_total_pence": line})
    if cleaned != cart:
        save_cart(cleaned)
    return rows, total


def create_order_from_cart(user, order_type, table_number, notes):
    rows, total = cart_details()
    if not rows:
        return None
    order = Order(
        user_id=user.id,
        order_type=order_type,
        table_number=table_number if order_type == "dine_in" else None,
        notes=notes or None,
        total_pence=total,
    )
    for r in rows:
        order.lines.append(
            OrderLine(
                menu_item_id=r["item"].id,
                item_name=r["item"].name,
                unit_price_pence=r["item"].price_pence,
                quantity=r["quantity"],
            )
        )
    db.session.add(order)
    db.session.commit()
    session.pop("cart", None)
    return order
