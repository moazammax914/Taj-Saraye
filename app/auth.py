"""Registration, login and logout."""
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_user, logout_user, login_required

from .extensions import db
from .forms import LoginForm, RegisterForm
from .models import User
from .security import is_safe_redirect

bp = Blueprint("auth", __name__)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(name=form.name.data.strip(), email=form.email.data.lower().strip(),
                    phone=form.phone.data or None)
        user.set_password(form.password.data)  # hashed (PBKDF2/scrypt) - never stored in plain text
        db.session.add(user)
        db.session.commit()
        flash("Account created - you can now log in.", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        # Same message for unknown user / wrong password to prevent account enumeration.
        if user and user.is_active and user.check_password(form.password.data):
            cart = session.get("cart")
            session.clear()  # prevent session fixation
            if cart:
                session["cart"] = cart
            login_user(user, remember=form.remember.data)
            flash(f"Welcome back, {user.name.split()[0]}!", "success")
            nxt = request.args.get("next")
            if is_safe_redirect(nxt):
                return redirect(nxt)
            return redirect(url_for("admin.dashboard") if user.is_staff else url_for("main.index"))
        flash("Invalid email or password.", "error")
    return render_template("auth/login.html", form=form)


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))
