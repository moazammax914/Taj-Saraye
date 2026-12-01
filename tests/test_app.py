"""Automated tests - IDs (TC-xx) map to the manual test plan in TEST_PLAN.md."""
from datetime import date, datetime, timedelta

from app.extensions import db
from app.models import MenuItem, Order, Reservation, User
from tests.conftest import login


def future_day(days=3):
    return (date.today() + timedelta(days=days)).isoformat()


# ----------------------------------------------------------------- public pages
def test_tc01_home_and_menu_render(client):
    assert client.get("/").status_code == 200
    r = client.get("/menu")
    assert r.status_code == 200
    assert b"Lamb Shank" in r.data
    assert b"Sold Out Dish" not in r.data  # unavailable dishes hidden


def test_tc02_menu_search_and_dietary_filter(client):
    assert b"Veg Curry" not in client.get("/menu?q=lamb").data
    r = client.get("/menu?diet=vegan")
    assert b"Veg Curry" in r.data and b"Lamb Shank" not in r.data


def test_tc03_404_page(client):
    r = client.get("/does-not-exist")
    assert r.status_code == 404 and b"Page not found" in r.data


# ----------------------------------------------------------------- authentication
def test_tc04_register_success_and_password_is_hashed(client, app):
    r = client.post("/auth/register", data={"name": "New User", "email": "New@example.com", "password": "Secret123x",
                                            "confirm": "Secret123x"}, follow_redirects=True)
    assert b"Account created" in r.data
    with app.app_context():
        u = User.query.filter_by(email="new@example.com").first()
        assert u and u.role == "customer" and u.password_hash != "Secret123x"


def test_tc05_register_validation(client):
    r = client.post("/auth/register", data={"name": "X", "email": "bad", "password": "short", "confirm": "nope"})
    assert r.status_code == 200
    assert b"error-text" in r.data
    r = client.post("/auth/register", data={"name": "Dup", "email": "cust@example.com", "password": "Secret123x",
                                            "confirm": "Secret123x"})
    assert b"already exists" in r.data


def test_tc06_login_logout(client):
    r = login(client)
    assert b"Welcome back" in r.data
    r = client.post("/auth/logout", follow_redirects=True)
    assert b"logged out" in r.data


def test_tc07_login_wrong_password_generic_message(client):
    r = login(client, password="wrong")
    assert b"Invalid email or password" in r.data
    r = login(client, email="nobody@example.com")
    assert b"Invalid email or password" in r.data  # same message: no user enumeration


def test_tc08_disabled_account_cannot_login(client, app):
    with app.app_context():
        User.query.filter_by(email="cust@example.com").first().is_active_account = False
        db.session.commit()
    assert b"Invalid email or password" in login(client).data


def test_tc09_open_redirect_blocked(client):
    r = client.post("/auth/login?next=https://evil.example/", data={"email": "cust@example.com", "password": "Passw0rd123"})
    assert r.status_code == 302 and "evil.example" not in r.headers["Location"]


# ----------------------------------------------------------------- cart & orders
def _first_item_id(app):
    with app.app_context():
        return MenuItem.query.filter_by(name="Lamb Shank").first().id


def test_tc10_add_to_cart_and_totals(client, app):
    iid = _first_item_id(app)
    client.post(f"/cart/add/{iid}")
    client.post(f"/cart/add/{iid}")
    r = client.get("/cart")
    assert b"\xc2\xa349.00" in r.data  # 2 x 24.50


def test_tc11_cart_json_endpoint(client, app):
    r = client.post(f"/cart/add/{_first_item_id(app)}", headers={"X-Requested-With": "fetch"})
    assert r.get_json()["count"] == 1


def test_tc12_cannot_add_unavailable_item(client, app):
    with app.app_context():
        bad = MenuItem.query.filter_by(name="Sold Out Dish").first().id
    assert client.post(f"/cart/add/{bad}").status_code == 404


def test_tc13_update_and_remove_cart_item(client, app):
    iid = _first_item_id(app)
    client.post(f"/cart/add/{iid}")
    client.post(f"/cart/update/{iid}", data={"quantity": "3"})
    assert b'value="3"' in client.get("/cart").data
    client.post(f"/cart/update/{iid}", data={"quantity": "0"})
    assert b"Your order is empty" in client.get("/cart").data


def test_tc14_checkout_requires_login(client, app):
    client.post(f"/cart/add/{_first_item_id(app)}")
    r = client.get("/checkout")
    assert r.status_code == 302 and "/auth/login" in r.headers["Location"]


def test_tc15_place_order_end_to_end(as_customer, app):
    iid = _first_item_id(app)
    as_customer.post(f"/cart/add/{iid}")
    r = as_customer.post("/checkout", data={"order_type": "pickup", "notes": "No salt"}, follow_redirects=True)
    assert b"sent to the kitchen" in r.data
    with app.app_context():
        o = Order.query.one()
        assert o.total_pence == 2450 and o.status == "placed" and o.lines[0].item_name == "Lamb Shank"
    assert b"Your order is empty" in as_customer.get("/cart").data  # cart cleared


def test_tc16_dine_in_requires_table_number(as_customer, app):
    as_customer.post(f"/cart/add/{_first_item_id(app)}")
    r = as_customer.post("/checkout", data={"order_type": "dine_in"})
    assert b"table number" in r.data


def test_tc17_customer_cannot_view_other_users_order(client, app):
    login(client, "cust@example.com")
    client.post(f"/cart/add/{_first_item_id(app)}")
    client.post("/checkout", data={"order_type": "pickup"})
    client.post("/auth/logout")
    login(client, "other@example.com")
    assert client.get("/account/orders/1").status_code == 404


def test_tc18_price_is_server_side(as_customer, app):
    """Tampering with form fields must not change prices."""
    iid = _first_item_id(app)
    as_customer.post(f"/cart/add/{iid}", data={"price": "1"})
    as_customer.post("/checkout", data={"order_type": "pickup", "total_pence": "1"})
    with app.app_context():
        assert Order.query.one().total_pence == 2450


# ----------------------------------------------------------------- reservations
def _book(client, time="19:00", party=2, day=None, email="g@example.com"):
    return client.post("/reserve", data={"guest_name": "Gina Guest", "guest_email": email,
                                         "guest_phone": "07700 900111", "party_size": party,
                                         "date": day or future_day(), "time": time, "notes": ""},
                       follow_redirects=True)


def test_tc19_guest_can_book(client, app):
    r = _book(client)
    assert b"You&#39;re booked in" in r.data or b"booked in" in r.data
    with app.app_context():
        res = Reservation.query.one()
        assert res.table.seats >= 2 and res.status == "confirmed"


def test_tc20_booking_in_past_rejected(client):
    r = _book(client, day=(date.today() - timedelta(days=1)).isoformat())
    assert b"future" in r.data


def test_tc21_party_too_large_rejected(client):
    assert b"error-text" in _book(client, party=50).data


def test_tc22_double_booking_prevented(client, app):
    # 2 tables only (2 seats + 4 seats). Fill both, third must fail.
    assert b"booked in" in _book(client, email="a@example.com").data
    assert b"booked in" in _book(client, email="b@example.com").data
    r = _book(client, email="c@example.com")
    assert b"no table is free" in r.data
    with app.app_context():
        assert Reservation.query.count() == 2


def test_tc23_availability_api(client):
    r = client.get(f"/api/availability?date={future_day()}&party=2")
    assert r.status_code == 200 and "19:00" in r.get_json()["slots"]
    _book(client, email="a@example.com")
    _book(client, email="b@example.com")
    assert "19:00" not in client.get(f"/api/availability?date={future_day()}&party=2").get_json()["slots"]
    assert client.get("/api/availability?date=nonsense&party=2").status_code == 400
    assert client.get(f"/api/availability?date={future_day()}&party=99").status_code == 400


def test_tc24_customer_can_cancel_own_booking(as_customer, app):
    _book(as_customer)
    r = as_customer.post("/account/reservations/1/cancel", follow_redirects=True)
    assert b"cancelled" in r.data
    with app.app_context():
        assert db.session.get(Reservation, 1).status == "cancelled"


def test_tc25_cancelled_booking_frees_table(client, app):
    _book(client, email="a@example.com")
    _book(client, email="b@example.com")
    with app.app_context():
        r = db.session.get(Reservation, 1)
        r.status = "cancelled"
        db.session.commit()
    assert b"booked in" in _book(client, email="c@example.com").data


# ----------------------------------------------------------------- access control
def test_tc26_anonymous_redirected_from_backoffice(client):
    r = client.get("/admin/")
    assert r.status_code == 302 and "/auth/login" in r.headers["Location"]


def test_tc27_customer_forbidden_from_backoffice(as_customer):
    assert as_customer.get("/admin/").status_code == 403
    assert as_customer.get("/admin/orders").status_code == 403


def test_tc28_staff_scope(as_staff):
    assert as_staff.get("/admin/").status_code == 200
    assert as_staff.get("/admin/orders").status_code == 200
    assert as_staff.get("/admin/reservations").status_code == 200
    assert as_staff.get("/admin/menu").status_code == 403  # admin only
    assert as_staff.get("/admin/users").status_code == 403


def test_tc29_staff_updates_order_status(as_staff, app):
    with app.app_context():
        db.session.add(Order(user_id=3, total_pence=100))
        db.session.commit()
    as_staff.post("/admin/orders/1/status", data={"status": "ready"})
    with app.app_context():
        assert db.session.get(Order, 1).status == "ready"
    assert as_staff.post("/admin/orders/1/status", data={"status": "bogus"}).status_code == 400


# ----------------------------------------------------------------- admin CRUD
def test_tc30_admin_menu_crud(as_admin, app):
    r = as_admin.post("/admin/menu/new", data={"category_id": 1, "name": "Test Soup", "description": "Warm and tasty",
                                               "price": "6.50", "is_available": "y"}, follow_redirects=True)
    assert b"added to the menu" in r.data
    with app.app_context():
        item = MenuItem.query.filter_by(name="Test Soup").one()
        assert item.price_pence == 650
        iid = item.id
    as_admin.post(f"/admin/menu/{iid}/edit", data={"category_id": 1, "name": "Test Soup 2", "description": "Warm and tasty",
                                                   "price": "7.25", "is_available": "y"})
    with app.app_context():
        assert db.session.get(MenuItem, iid).price_pence == 725
    as_admin.post(f"/admin/menu/{iid}/toggle")
    with app.app_context():
        assert db.session.get(MenuItem, iid).is_available is False
    as_admin.post(f"/admin/menu/{iid}/delete")
    with app.app_context():
        assert db.session.get(MenuItem, iid) is None


def test_tc31_invalid_price_rejected(as_admin):
    r = as_admin.post("/admin/menu/new", data={"category_id": 1, "name": "Bad", "description": "Whatever it is",
                                               "price": "abc"})
    assert b"Enter a price" in r.data


def test_tc32_admin_cannot_demote_self_and_can_change_others(as_admin, app):
    as_admin.post("/admin/users/1/role", data={"role": "customer"})
    with app.app_context():
        assert db.session.get(User, 1).role == "admin"
    as_admin.post("/admin/users/3/role", data={"role": "staff"})
    with app.app_context():
        assert db.session.get(User, 3).role == "staff"


def test_tc33_category_with_items_cannot_be_deleted(as_admin):
    r = as_admin.post("/admin/categories/1/delete", follow_redirects=True)
    assert b"first" in r.data


def test_tc34_table_crud(as_admin, app):
    as_admin.post("/admin/tables/new", data={"number": 9, "seats": 6, "is_active": "y"})
    r = as_admin.post("/admin/tables/new", data={"number": 9, "seats": 6, "is_active": "y"})
    assert b"already exists" in r.data


def test_tc35_reports_render(as_admin):
    assert as_admin.get("/admin/reports").status_code == 200


# ----------------------------------------------------------------- security
def test_tc36_security_headers(client):
    r = client.get("/")
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert "default-src 'self'" in r.headers["Content-Security-Policy"]
    assert r.headers["X-Frame-Options"] == "DENY"


def test_tc37_csrf_enforced():
    from app import create_app
    from config import TestConfig

    class CsrfOn(TestConfig):
        WTF_CSRF_ENABLED = True

    app = create_app(CsrfOn)
    c = app.test_client()
    r = c.post("/auth/login", data={"email": "a@example.com", "password": "x"})
    assert r.status_code == 400


def test_tc38_xss_is_escaped(as_customer, app):
    as_customer.post("/checkout", data={})  # empty cart redirect, ensure no crash
    _book(as_customer, email="x@example.com")
    with app.app_context():
        r = Reservation.query.first()
        r.notes = "<script>alert(1)</script>"
        db.session.commit()
    staff = as_customer.application.test_client()
    login(staff, "staff@example.com")
    resp = staff.get("/admin/reservations")
    html = resp.data
    assert b"<script>alert(1)</script>" not in html and b"&lt;script&gt;" in html


def test_tc39_sql_injection_in_search_is_harmless(client):
    r = client.get("/menu?q=' OR 1=1; DROP TABLE users;--")
    assert r.status_code == 200
    assert client.get("/menu").status_code == 200
