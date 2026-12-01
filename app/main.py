"""Public pages, menu, cart/orders and reservations."""
from datetime import date, datetime

from flask import (Blueprint, abort, current_app, flash, jsonify, redirect,
                   render_template, request, url_for)
from flask_login import current_user, login_required

from .extensions import db
from .forms import CheckoutForm, ContactForm, ReservationForm
from .models import Category, ContactMessage, MenuItem, Order, Reservation
from .services import (available_slots, cart_count, cart_details, create_order_from_cart,
                       find_free_table, get_cart, save_cart, validate_booking_window)

bp = Blueprint("main", __name__)


# --------------------------------------------------------------------------- #
# Public pages
# --------------------------------------------------------------------------- #
@bp.route("/")
def index():
    featured = (MenuItem.query.filter_by(is_available=True)
                .order_by(MenuItem.price_pence.desc()).limit(3).all())
    return render_template("index.html", featured=featured, all_categories=_all_categories())


def _all_categories():
    return Category.query.order_by(Category.display_order, Category.name).all()


def _menu_context(active=None):
    q = request.args.get("q", "").strip()[:60]
    diet = request.args.get("diet", "")
    query = MenuItem.query.filter_by(is_available=True)
    if active:
        query = query.filter_by(category_id=active.id)
    if q:
        like = f"%{q}%"
        query = query.filter(MenuItem.name.ilike(like) | MenuItem.description.ilike(like))
    if diet == "vegetarian":
        query = query.filter_by(is_vegetarian=True)
    elif diet == "vegan":
        query = query.filter_by(is_vegan=True)
    elif diet == "gluten_free":
        query = query.filter_by(is_gluten_free=True)
    items = query.all()
    by_cat = {}
    for item in items:
        by_cat.setdefault(item.category_id, []).append(item)
    all_cats = _all_categories()
    return dict(categories=[c for c in all_cats if c.id in by_cat], by_cat=by_cat, q=q, diet=diet,
                total=len(items), all_categories=all_cats, active=active)


@bp.route("/menu")
def menu():
    return render_template("menu.html", **_menu_context())


@bp.route("/menu/<slug>")
def menu_category(slug):
    cat = next((c for c in _all_categories() if c.slug == slug), None)
    if cat is None:
        abort(404)
    return render_template("menu.html", **_menu_context(cat))


@bp.route("/about")
def about():
    return render_template("about.html", all_categories=_all_categories())


@bp.route("/contact", methods=["GET", "POST"])
def contact():
    form = ContactForm()
    if request.method == "GET" and current_user.is_authenticated:
        form.name.data = current_user.name
        form.email.data = current_user.email
        form.phone.data = current_user.phone
    if form.validate_on_submit():
        db.session.add(ContactMessage(name=form.name.data.strip(), email=form.email.data.lower().strip(),
                                      phone=form.phone.data or None, subject=form.subject.data,
                                      message=form.message.data.strip()))
        db.session.commit()
        flash("Thank you, your message has been sent. We will reply as soon as we can.", "success")
        return redirect(url_for("main.contact"))
    return render_template("contact.html", form=form)


# --------------------------------------------------------------------------- #
# Cart + checkout
# --------------------------------------------------------------------------- #
def _wants_json():
    return request.headers.get("X-Requested-With") == "fetch"


@bp.route("/cart")
def cart():
    rows, total = cart_details()
    return render_template("cart.html", rows=rows, total=total)


@bp.route("/cart/add/<int:item_id>", methods=["POST"])
def cart_add(item_id):
    item = db.session.get(MenuItem, item_id)
    if not item or not item.is_available:
        if _wants_json():
            return jsonify(ok=False, error="Item unavailable"), 404
        abort(404)
    cart = get_cart()
    cap = current_app.config["MAX_ITEM_QUANTITY"]
    cart[item_id] = min(cart.get(item_id, 0) + 1, cap)
    save_cart(cart)
    if _wants_json():
        return jsonify(ok=True, count=cart_count(), name=item.name)
    flash(f"Added {item.name} to your order.", "success")
    return redirect(request.referrer or url_for("main.menu"))


@bp.route("/cart/update/<int:item_id>", methods=["POST"])
def cart_update(item_id):
    try:
        qty = int(request.form.get("quantity", 0))
    except ValueError:
        abort(400)
    qty = max(0, min(qty, current_app.config["MAX_ITEM_QUANTITY"]))
    cart = get_cart()
    if item_id in cart:
        cart[item_id] = qty
        save_cart(cart)
    return redirect(url_for("main.cart"))


@bp.route("/cart/clear", methods=["POST"])
def cart_clear():
    save_cart({})
    flash("Your order has been cleared.", "info")
    return redirect(url_for("main.cart"))


@bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    rows, total = cart_details()
    if not rows:
        flash("Your order is empty - add something from the menu first.", "info")
        return redirect(url_for("main.menu"))
    form = CheckoutForm()
    if form.validate_on_submit():
        order = create_order_from_cart(current_user, form.order_type.data,
                                       form.table_number.data, form.notes.data)
        flash("Thank you! Your order has been sent to the kitchen.", "success")
        return redirect(url_for("main.order_detail", order_id=order.id))
    return render_template("checkout.html", form=form, rows=rows, total=total)


@bp.route("/account/orders")
@login_required
def my_orders():
    orders = current_user.orders.order_by(Order.created_at.desc()).all()
    return render_template("account/orders.html", orders=orders)


@bp.route("/account/orders/<int:order_id>")
@login_required
def order_detail(order_id):
    order = db.session.get(Order, order_id)
    if not order or (order.user_id != current_user.id and not current_user.is_staff):
        abort(404)  # don't reveal whether other users' orders exist
    return render_template("account/order_detail.html", order=order)


# --------------------------------------------------------------------------- #
# Reservations
# --------------------------------------------------------------------------- #
@bp.route("/reserve", methods=["GET", "POST"])
def reserve():
    form = ReservationForm()
    if request.method == "GET" and current_user.is_authenticated:
        form.guest_name.data = current_user.name
        form.guest_email.data = current_user.email
        form.guest_phone.data = current_user.phone
    if form.validate_on_submit():
        err = validate_booking_window(form.date.data)
        start = None
        if not err:
            hh, mm = map(int, form.time.data.split(":"))
            start = datetime(form.date.data.year, form.date.data.month, form.date.data.day, hh, mm)
            if start <= datetime.now():
                err = "That time has already passed."
        if err:
            form.date.errors.append(err)
        else:
            table = find_free_table(start, form.party_size.data)
            if not table:
                form.time.errors.append("Sorry, no table is free at that time. Please pick another slot.")
            else:
                res = Reservation(
                    user_id=current_user.id if current_user.is_authenticated else None,
                    table_id=table.id,
                    guest_name=form.guest_name.data.strip(),
                    guest_email=form.guest_email.data.lower().strip(),
                    guest_phone=form.guest_phone.data.strip(),
                    party_size=form.party_size.data,
                    starts_at=start,
                    notes=form.notes.data or None,
                    status="confirmed",
                )
                db.session.add(res)
                db.session.commit()
                return redirect(url_for("main.reservation_confirmed", res_id=res.id,
                                        email=res.guest_email))
    return render_template("reserve.html", form=form, today=date.today().isoformat(),
                           max_days=current_app.config["MAX_ADVANCE_DAYS"])


@bp.route("/reserve/confirmed/<int:res_id>")
def reservation_confirmed(res_id):
    res = db.session.get(Reservation, res_id)
    # Guests prove ownership with the email used to book; users with their account.
    email = request.args.get("email", "").lower()
    owner = current_user.is_authenticated and (res and (res.user_id == current_user.id or current_user.is_staff))
    if not res or not (owner or email == res.guest_email):
        abort(404)
    return render_template("reservation_confirmed.html", res=res)


@bp.route("/api/availability")
def api_availability():
    """JSON endpoint used by the booking form to show only free time slots."""
    try:
        day = date.fromisoformat(request.args.get("date", ""))
        party = int(request.args.get("party", 0))
    except ValueError:
        return jsonify(error="Invalid date or party size"), 400
    if not 1 <= party <= current_app.config["MAX_PARTY_SIZE"]:
        return jsonify(error="Invalid party size"), 400
    err = validate_booking_window(day)
    if err:
        return jsonify(error=err), 400
    return jsonify(date=day.isoformat(), slots=available_slots(day, party))


@bp.route("/account/reservations")
@login_required
def my_reservations():
    items = current_user.reservations.order_by(Reservation.starts_at.desc()).all()
    return render_template("account/reservations.html", reservations=items, now=datetime.now())


@bp.route("/account/reservations/<int:res_id>/cancel", methods=["POST"])
@login_required
def cancel_reservation(res_id):
    res = db.session.get(Reservation, res_id)
    if not res or res.user_id != current_user.id:
        abort(404)
    if res.status in ("pending", "confirmed") and res.starts_at > datetime.now():
        res.status = "cancelled"
        db.session.commit()
        flash("Your reservation has been cancelled.", "info")
    else:
        flash("This reservation can no longer be cancelled.", "error")
    return redirect(url_for("main.my_reservations"))
