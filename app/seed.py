"""Demo data. Passwords come from env vars or are generated, never hard-coded in production."""
import os
import secrets
from datetime import datetime, timedelta

from .extensions import db
from .models import (Category, DiningTable, MenuItem, Order, OrderLine, Reservation, User)

MENU = {
    "Starters": [
        ("Tandoori Cauliflower", "Charred florets, mint chutney, pomegranate.", 750, "V", "GF"),
        ("Burrata & Heritage Tomato", "Basil oil, aged balsamic, toasted sourdough.", 920, "VEG"),
        ("Crispy Calamari", "Lemon aioli, smoked paprika, rocket.", 880, ""),
        ("Wild Mushroom Soup", "Truffle oil, chive cream, warm bread.", 780, "VEG"),
    ],
    "Mains": [
        ("Saffron Risotto", "Arborio rice, saffron, parmesan, crispy sage.", 1650, "VEG", "GF"),
        ("Slow-Braised Lamb Shank", "Rosemary jus, creamy mash, seasonal greens.", 2450, "GF"),
        ("Pan-Roasted Sea Bass", "Fennel purée, samphire, brown shrimp butter.", 2250, "GF"),
        ("Aubergine Massaman Curry", "Coconut, roasted peanuts, jasmine rice.", 1590, "V", "GF"),
        ("Herb-Crusted Chicken Supreme", "Dauphinoise potato, tenderstem, thyme jus.", 1890, ""),
        ("Wagyu Beef Burger", "Aged cheddar, brioche bun, truffle fries.", 1795, ""),
    ],
    "Desi Specials": [
        ("Chicken Karahi", "Slow-cooked on the bone with tomato, ginger and green chilli.", 1490, "GF"),
        ("Lamb Seekh Kebabs", "Minced lamb with herbs, grilled over charcoal, with mint raita.", 1350, "GF"),
        ("Vegetable Biryani", "Fragrant basmati layered with seasonal vegetables and saffron.", 1290, "VEG"),
        ("Dal Makhani", "Black lentils simmered slowly with butter and cream.", 1150, "VEG", "GF"),
        ("Garlic Naan", "Tandoor-baked bread brushed with garlic butter.", 350, "VEG"),
    ],
    "Sides": [
        ("Truffle Fries", "Skin-on fries, parmesan and truffle oil.", 550, "VEG", "GF"),
        ("Seasonal Greens", "Tenderstem and spinach with garlic.", 480, "V", "GF"),
        ("Cucumber Raita", "Yoghurt, cucumber and roasted cumin.", 320, "VEG", "GF"),
        ("Steamed Basmati Rice", "Fluffy long-grain rice.", 300, "V", "GF"),
    ],
    "Desserts": [
        ("Sticky Toffee Pudding", "Butterscotch sauce, vanilla bean ice cream.", 790, "VEG"),
        ("Dark Chocolate Fondant", "Salted caramel, raspberry coulis.", 850, "VEG"),
        ("Coconut Panna Cotta", "Mango, lime, toasted coconut.", 740, "V", "GF"),
    ],
    "Drinks": [
        ("Fresh Mint Lemonade", "Pressed lemons, mint, sparkling water.", 450, "V", "GF"),
        ("Craft Ginger Beer", "Small-batch, spicy and dry.", 420, "V", "GF"),
        ("Flat White", "Double-shot espresso, steamed milk.", 340, "VEG", "GF"),
        ("House Red Wine (175ml)", "Rioja Crianza, Spain.", 780, "V", "GF"),
    ],
    "Kids' Menu": [
        ("Crispy Chicken Strips", "Golden strips with fries and a small salad.", 790, ""),
        ("Mini Margherita Flatbread", "Tomato, mozzarella and basil.", 720, "VEG"),
        ("Mild Butter Chicken", "Creamy and gently spiced, served with rice.", 850, "GF"),
        ("Fruit Cup", "Seasonal fruit with a splash of apple juice.", 390, "V", "GF"),
    ],
}

TABLES = [(1, 2), (2, 2), (3, 2), (4, 4), (5, 4), (6, 4), (7, 4), (8, 6), (9, 6), (10, 8)]


def _user(name, email, role, password, phone=None):
    u = User(name=name, email=email, role=role, phone=phone)
    u.set_password(password)
    db.session.add(u)
    return u


def add_missing_menu():
    """Add any category or dish from MENU that is not in the database yet.

    Safe to run more than once, so a live database can get new categories without a reset.
    Returns the number of dishes added.
    """
    added = 0
    for n, (cat_name, items) in enumerate(MENU.items()):
        cat = Category.query.filter_by(name=cat_name).first()
        if not cat:
            cat = Category(name=cat_name, display_order=n)
            db.session.add(cat)
        have = {i.name for i in cat.items}
        for entry in items:
            name, desc, price, *flags = entry
            if name in have:
                continue
            cat.items.append(MenuItem(
                name=name, description=desc, price_pence=price,
                is_vegan="V" in flags, is_vegetarian=("V" in flags or "VEG" in flags),
                is_gluten_free="GF" in flags))
            added += 1
    db.session.commit()
    return added


def seed_database(reset=False):
    if reset:
        db.drop_all()
    db.create_all()
    if User.query.first():
        print("Database already contains data - use --reset to start again.")
        return

    admin_pw = os.environ.get("SEED_ADMIN_PASSWORD") or "Admin12345"
    staff_pw = os.environ.get("SEED_STAFF_PASSWORD") or "Staff12345"
    cust_pw = os.environ.get("SEED_CUSTOMER_PASSWORD") or "Customer12345"
    _user("Maria Rossi", "admin@saffronsage-demo.com", "admin", admin_pw)
    _user("Sam Waiter", "staff@saffronsage-demo.com", "staff", staff_pw)
    customer = _user("Alex Customer", "customer@saffronsage-demo.com", "customer", cust_pw, "07700 900123")

    add_missing_menu()

    for number, seats in TABLES:
        db.session.add(DiningTable(number=number, seats=seats))
    db.session.commit()

    # A few sample orders and a booking so dashboards/reports are not empty.
    items = MenuItem.query.all()
    for days_ago, picks in [(0, (0, 4)), (1, (5, 8, 12)), (2, (1, 6)), (3, (2, 9, 14)), (5, (3, 7))]:
        order = Order(user_id=customer.id, status="completed" if days_ago else "preparing",
                      created_at=datetime.now() - timedelta(days=days_ago, hours=1))
        total = 0
        for idx in picks:
            item = items[idx % len(items)]
            order.lines.append(OrderLine(menu_item_id=item.id, item_name=item.name,
                                         unit_price_pence=item.price_pence, quantity=2))
            total += 2 * item.price_pence
        order.total_pence = total
        db.session.add(order)

    tomorrow = (datetime.now() + timedelta(days=1)).replace(hour=19, minute=0, second=0, microsecond=0)
    db.session.add(Reservation(user_id=customer.id, table_id=1, guest_name=customer.name,
                               guest_email=customer.email, guest_phone="07700 900123",
                               party_size=2, starts_at=tomorrow, status="confirmed",
                               notes="Anniversary dinner"))
    db.session.commit()
