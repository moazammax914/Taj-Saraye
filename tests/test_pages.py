"""Tests for the About and Contact pages, menu category pages and contact messages (TC-40 onwards)."""
from app.extensions import db
from app.models import Category, ContactMessage


def test_tc40_about_and_contact_pages_render(client):
    assert client.get("/about").status_code == 200
    r = client.get("/contact")
    assert r.status_code == 200 and b"07346746254" in r.data


def test_tc41_contact_form_saves_message(client, app):
    r = client.post("/contact", data={"name": "Sara Khan", "email": "sara@example.com", "phone": "",
                                      "subject": "Booking help", "message": "Can you seat a party of ten?"},
                    follow_redirects=True)
    assert b"message has been sent" in r.data
    with app.app_context():
        m = ContactMessage.query.one()
        assert m.name == "Sara Khan" and m.is_read is False


def test_tc42_contact_form_validation(client, app):
    r = client.post("/contact", data={"name": "S", "email": "bad", "subject": "Booking help", "message": "short"})
    assert r.status_code == 200 and b"error-text" in r.data
    with app.app_context():
        assert ContactMessage.query.count() == 0


def test_tc43_category_page(client):
    r = client.get("/menu/mains")
    assert r.status_code == 200 and b"Lamb Shank" in r.data
    assert client.get("/menu/not-a-category").status_code == 404


def test_tc44_category_slug_handles_punctuation(app):
    assert Category(name="Kids' Menu").slug == "kids-menu"
    assert Category(name="Desi Specials").slug == "desi-specials"


def test_tc45_messages_are_staff_only(as_customer):
    assert as_customer.get("/admin/messages").status_code == 403


def test_tc46_staff_can_read_and_mark_messages(as_staff, app):
    with app.app_context():
        db.session.add(ContactMessage(name="A", email="a@example.com", subject="Feedback",
                                      message="Lovely evening, thank you"))
        db.session.commit()
    assert b"Lovely evening" in as_staff.get("/admin/messages").data
    as_staff.post("/admin/messages/1/read")
    with app.app_context():
        assert db.session.get(ContactMessage, 1).is_read is True


def test_tc47_add_missing_menu_is_repeatable(app):
    from app.seed import add_missing_menu

    with app.app_context():
        first = add_missing_menu()
        second = add_missing_menu()
        assert first > 0 and second == 0
        assert Category.query.filter_by(name="Desi Specials").count() == 1
