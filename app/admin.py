"""Staff and manager back-office: orders, reservations, menu, tables, users, reports."""
from datetime import date, datetime, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import func

from .extensions import db
from .forms import CategoryForm, MenuItemForm, TableForm
from .models import (ACTIVE_RESERVATION_STATUSES, ORDER_STATUSES, RESERVATION_STATUSES, ROLES,
                     Category, ContactMessage, DiningTable, MenuItem, Order, OrderLine, Reservation, User)
from .security import admin_required, staff_required

bp = Blueprint("admin", __name__)


def _pence(text: str) -> int:
    return int(round(float(text) * 100))


# --------------------------------------------------------------------------- #
# Dashboard
# --------------------------------------------------------------------------- #
@bp.route("/")
@staff_required
def dashboard():
    today_start = datetime.combine(date.today(), datetime.min.time())
    tomorrow = today_start + timedelta(days=1)
    stats = {
        "open_orders": Order.query.filter(Order.status.in_(("placed", "preparing", "ready"))).count(),
        "orders_today": Order.query.filter(Order.created_at >= today_start).count(),
        "revenue_today": db.session.query(func.coalesce(func.sum(Order.total_pence), 0)).filter(
            Order.created_at >= today_start, Order.status != "cancelled").scalar(),
        "reservations_today": Reservation.query.filter(
            Reservation.starts_at >= today_start, Reservation.starts_at < tomorrow,
            Reservation.status.in_(ACTIVE_RESERVATION_STATUSES)).count(),
        "unread_messages": ContactMessage.query.filter_by(is_read=False).count(),
    }
    open_orders = (Order.query.filter(Order.status.in_(("placed", "preparing", "ready")))
                   .order_by(Order.created_at).limit(8).all())
    upcoming = (Reservation.query.filter(Reservation.starts_at >= datetime.now(),
                                         Reservation.status.in_(ACTIVE_RESERVATION_STATUSES))
                .order_by(Reservation.starts_at).limit(8).all())
    return render_template("admin/dashboard.html", stats=stats, open_orders=open_orders, upcoming=upcoming)


# --------------------------------------------------------------------------- #
# Orders
# --------------------------------------------------------------------------- #
@bp.route("/orders")
@staff_required
def orders():
    status = request.args.get("status", "")
    q = Order.query.order_by(Order.created_at.desc())
    if status in ORDER_STATUSES:
        q = q.filter_by(status=status)
    return render_template("admin/orders.html", orders=q.limit(100).all(), status=status,
                           statuses=ORDER_STATUSES)


@bp.route("/orders/<int:order_id>/status", methods=["POST"])
@staff_required
def order_status(order_id):
    order = db.get_or_404(Order, order_id)
    new = request.form.get("status", "")
    if new not in ORDER_STATUSES:
        abort(400)
    order.status = new
    db.session.commit()
    flash(f"Order #{order.id} marked {new}.", "success")
    return redirect(request.referrer or url_for("admin.orders"))


# --------------------------------------------------------------------------- #
# Reservations
# --------------------------------------------------------------------------- #
@bp.route("/reservations")
@staff_required
def reservations():
    scope = request.args.get("scope", "upcoming")
    q = Reservation.query
    if scope == "upcoming":
        q = q.filter(Reservation.starts_at >= datetime.combine(date.today(), datetime.min.time())) \
             .order_by(Reservation.starts_at)
    else:
        q = q.order_by(Reservation.starts_at.desc())
    return render_template("admin/reservations.html", reservations=q.limit(150).all(), scope=scope,
                           statuses=RESERVATION_STATUSES)


@bp.route("/reservations/<int:res_id>/status", methods=["POST"])
@staff_required
def reservation_status(res_id):
    res = db.get_or_404(Reservation, res_id)
    new = request.form.get("status", "")
    if new not in RESERVATION_STATUSES:
        abort(400)
    res.status = new
    db.session.commit()
    flash(f"Reservation #{res.id} marked {new.replace('_', ' ')}.", "success")
    return redirect(request.referrer or url_for("admin.reservations"))


# --------------------------------------------------------------------------- #
# Contact messages
# --------------------------------------------------------------------------- #
@bp.route("/messages")
@staff_required
def messages():
    unread_only = request.args.get("show") == "unread"
    q = ContactMessage.query.order_by(ContactMessage.created_at.desc())
    if unread_only:
        q = q.filter_by(is_read=False)
    return render_template("admin/messages.html", messages=q.limit(100).all(), unread_only=unread_only)


@bp.route("/messages/<int:msg_id>/read", methods=["POST"])
@staff_required
def message_read(msg_id):
    msg = db.get_or_404(ContactMessage, msg_id)
    msg.is_read = not msg.is_read
    db.session.commit()
    return redirect(request.referrer or url_for("admin.messages"))


# --------------------------------------------------------------------------- #
# Menu management (CRUD)
# --------------------------------------------------------------------------- #
@bp.route("/menu")
@admin_required
def menu_list():
    cats = Category.query.order_by(Category.display_order, Category.name).all()
    return render_template("admin/menu_list.html", categories=cats)


def _fill_category_choices(form):
    form.category_id.choices = [(c.id, c.name) for c in Category.query.order_by(Category.display_order, Category.name)]


@bp.route("/menu/new", methods=["GET", "POST"])
@admin_required
def menu_new():
    form = MenuItemForm()
    _fill_category_choices(form)
    if not form.category_id.choices:
        flash("Create a category first.", "info")
        return redirect(url_for("admin.category_new"))
    if form.validate_on_submit():
        item = MenuItem(category_id=form.category_id.data, name=form.name.data.strip(),
                        description=form.description.data.strip(), price_pence=_pence(form.price.data),
                        is_vegetarian=form.is_vegetarian.data, is_vegan=form.is_vegan.data,
                        is_gluten_free=form.is_gluten_free.data, is_available=form.is_available.data)
        if item.is_vegan:
            item.is_vegetarian = True
        db.session.add(item)
        db.session.commit()
        flash(f"'{item.name}' added to the menu.", "success")
        return redirect(url_for("admin.menu_list"))
    return render_template("admin/form.html", form=form, title="Add a dish", back=url_for("admin.menu_list"))


@bp.route("/menu/<int:item_id>/edit", methods=["GET", "POST"])
@admin_required
def menu_edit(item_id):
    item = db.get_or_404(MenuItem, item_id)
    form = MenuItemForm(obj=item)
    _fill_category_choices(form)
    if request.method == "GET":
        form.price.data = f"{item.price_pence / 100:.2f}"
    if form.validate_on_submit():
        item.category_id = form.category_id.data
        item.name = form.name.data.strip()
        item.description = form.description.data.strip()
        item.price_pence = _pence(form.price.data)
        item.is_vegetarian = form.is_vegetarian.data or form.is_vegan.data
        item.is_vegan = form.is_vegan.data
        item.is_gluten_free = form.is_gluten_free.data
        item.is_available = form.is_available.data
        db.session.commit()
        flash(f"'{item.name}' updated.", "success")
        return redirect(url_for("admin.menu_list"))
    return render_template("admin/form.html", form=form, title=f"Edit {item.name}", back=url_for("admin.menu_list"))


@bp.route("/menu/<int:item_id>/toggle", methods=["POST"])
@admin_required
def menu_toggle(item_id):
    item = db.get_or_404(MenuItem, item_id)
    item.is_available = not item.is_available
    db.session.commit()
    flash(f"'{item.name}' is now {'available' if item.is_available else 'sold out'}.", "success")
    return redirect(url_for("admin.menu_list"))


@bp.route("/menu/<int:item_id>/delete", methods=["POST"])
@admin_required
def menu_delete(item_id):
    item = db.get_or_404(MenuItem, item_id)
    OrderLine.query.filter_by(menu_item_id=item.id).update({"menu_item_id": None})  # keep order history
    name = item.name
    db.session.delete(item)
    db.session.commit()
    flash(f"'{name}' deleted.", "info")
    return redirect(url_for("admin.menu_list"))


# --------------------------------------------------------------------------- #
# Categories
# --------------------------------------------------------------------------- #
@bp.route("/categories/new", methods=["GET", "POST"])
@admin_required
def category_new():
    form = CategoryForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        if Category.query.filter(func.lower(Category.name) == name.lower()).first():
            form.name.errors.append("A category with this name already exists.")
        else:
            db.session.add(Category(name=name, display_order=form.display_order.data or 0))
            db.session.commit()
            flash("Category created.", "success")
            return redirect(url_for("admin.menu_list"))
    return render_template("admin/form.html", form=form, title="Add a category", back=url_for("admin.menu_list"))


@bp.route("/categories/<int:cat_id>/edit", methods=["GET", "POST"])
@admin_required
def category_edit(cat_id):
    cat = db.get_or_404(Category, cat_id)
    form = CategoryForm(obj=cat)
    if form.validate_on_submit():
        name = form.name.data.strip()
        clash = Category.query.filter(func.lower(Category.name) == name.lower(), Category.id != cat.id).first()
        if clash:
            form.name.errors.append("A category with this name already exists.")
        else:
            cat.name, cat.display_order = name, form.display_order.data or 0
            db.session.commit()
            flash("Category updated.", "success")
            return redirect(url_for("admin.menu_list"))
    return render_template("admin/form.html", form=form, title=f"Edit {cat.name}", back=url_for("admin.menu_list"))


@bp.route("/categories/<int:cat_id>/delete", methods=["POST"])
@admin_required
def category_delete(cat_id):
    cat = db.get_or_404(Category, cat_id)
    if cat.items:
        flash("Move or delete the dishes in this category first.", "error")
    else:
        db.session.delete(cat)
        db.session.commit()
        flash("Category deleted.", "info")
    return redirect(url_for("admin.menu_list"))


# --------------------------------------------------------------------------- #
# Tables
# --------------------------------------------------------------------------- #
@bp.route("/tables")
@admin_required
def tables():
    return render_template("admin/tables.html", tables=DiningTable.query.order_by(DiningTable.number).all())


@bp.route("/tables/new", methods=["GET", "POST"])
@admin_required
def table_new():
    form = TableForm()
    if form.validate_on_submit():
        if DiningTable.query.filter_by(number=form.number.data).first():
            form.number.errors.append("That table number already exists.")
        else:
            db.session.add(DiningTable(number=form.number.data, seats=form.seats.data,
                                       is_active=form.is_active.data))
            db.session.commit()
            flash("Table added.", "success")
            return redirect(url_for("admin.tables"))
    return render_template("admin/form.html", form=form, title="Add a table", back=url_for("admin.tables"))


@bp.route("/tables/<int:table_id>/edit", methods=["GET", "POST"])
@admin_required
def table_edit(table_id):
    table = db.get_or_404(DiningTable, table_id)
    form = TableForm(obj=table)
    if form.validate_on_submit():
        clash = DiningTable.query.filter(DiningTable.number == form.number.data, DiningTable.id != table.id).first()
        if clash:
            form.number.errors.append("That table number already exists.")
        else:
            table.number, table.seats, table.is_active = form.number.data, form.seats.data, form.is_active.data
            db.session.commit()
            flash("Table updated.", "success")
            return redirect(url_for("admin.tables"))
    return render_template("admin/form.html", form=form, title=f"Edit table {table.number}", back=url_for("admin.tables"))


@bp.route("/tables/<int:table_id>/delete", methods=["POST"])
@admin_required
def table_delete(table_id):
    table = db.get_or_404(DiningTable, table_id)
    if table.reservations:
        table.is_active = False
        flash("This table has booking history, so it was taken out of service instead of deleted.", "info")
    else:
        db.session.delete(table)
        flash("Table deleted.", "info")
    db.session.commit()
    return redirect(url_for("admin.tables"))


# --------------------------------------------------------------------------- #
# Users
# --------------------------------------------------------------------------- #
@bp.route("/users")
@admin_required
def users():
    return render_template("admin/users.html", users=User.query.order_by(User.created_at.desc()).all(),
                           roles=ROLES)


@bp.route("/users/<int:user_id>/role", methods=["POST"])
@admin_required
def user_role(user_id):
    user = db.get_or_404(User, user_id)
    role = request.form.get("role", "")
    if role not in ROLES:
        abort(400)
    if user.id == current_user.id:
        flash("You cannot change your own role.", "error")
    else:
        user.role = role
        db.session.commit()
        flash(f"{user.name} is now {role}.", "success")
    return redirect(url_for("admin.users"))


@bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@admin_required
def user_toggle(user_id):
    user = db.get_or_404(User, user_id)
    if user.id == current_user.id:
        flash("You cannot disable your own account.", "error")
    else:
        user.is_active_account = not user.is_active_account
        db.session.commit()
        flash(f"{user.name}'s account is now {'active' if user.is_active_account else 'disabled'}.", "success")
    return redirect(url_for("admin.users"))


# --------------------------------------------------------------------------- #
# Reports
# --------------------------------------------------------------------------- #
@bp.route("/reports")
@admin_required
def reports():
    days = 7
    start = datetime.combine(date.today() - timedelta(days=days - 1), datetime.min.time())
    rows = (db.session.query(func.date(Order.created_at), func.count(Order.id), func.sum(Order.total_pence))
            .filter(Order.created_at >= start, Order.status != "cancelled")
            .group_by(func.date(Order.created_at)).all())
    by_day = {str(d): (n, s) for d, n, s in rows}
    daily = []
    for i in range(days):
        d = (start + timedelta(days=i)).date()
        n, s = by_day.get(d.isoformat(), (0, 0))
        daily.append({"date": d, "orders": n, "revenue": s or 0})
    peak = max((d["revenue"] for d in daily), default=0) or 1
    for d in daily:
        d["pct"] = round(d["revenue"] * 100 / peak)
    top = (db.session.query(OrderLine.item_name, func.sum(OrderLine.quantity).label("qty"),
                            func.sum(OrderLine.quantity * OrderLine.unit_price_pence).label("rev"))
           .join(Order).filter(Order.status != "cancelled")
           .group_by(OrderLine.item_name).order_by(func.sum(OrderLine.quantity).desc()).limit(5).all())
    return render_template("admin/reports.html", daily=daily, top=top,
                           total_revenue=sum(d["revenue"] for d in daily),
                           total_orders=sum(d["orders"] for d in daily))
