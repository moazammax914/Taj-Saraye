"""WTForms definitions - server-side validation + CSRF protection."""
from flask import current_app
from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    Regexp,
    ValidationError,
)

from .models import ROLES, User

PHONE_RE = r"^[0-9+()\-\s]{7,20}$"


def strong_password(form, field):
    pw = field.data or ""
    if not (any(c.isalpha() for c in pw) and any(c.isdigit() for c in pw)):
        raise ValidationError("Password must contain at least one letter and one number.")


class RegisterForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(2, 80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField("Phone (optional)", validators=[Optional(), Regexp(PHONE_RE, message="Enter a valid phone number.")])
    password = PasswordField("Password", validators=[DataRequired(), Length(8, 128), strong_password])
    confirm = PasswordField("Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords must match.")])
    submit = SubmitField("Create account")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower().strip()).first():
            raise ValidationError("An account with this email already exists.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Keep me signed in")
    submit = SubmitField("Log in")


class ReservationForm(FlaskForm):
    guest_name = StringField("Name", validators=[DataRequired(), Length(2, 80)])
    guest_email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    guest_phone = StringField("Phone", validators=[DataRequired(), Regexp(PHONE_RE, message="Enter a valid phone number.")])
    party_size = IntegerField("Party size", validators=[DataRequired(), NumberRange(1, 12)], default=2)
    date = DateField("Date", validators=[DataRequired()])
    time = SelectField("Time", choices=[], validators=[DataRequired()])
    notes = TextAreaField("Special requests (allergies, occasion)", validators=[Optional(), Length(max=300)])
    submit = SubmitField("Request booking")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.time.choices = [(s, s) for s in current_app.config["OPENING_SLOTS"]]
        self.party_size.validators = [
            DataRequired(),
            NumberRange(1, current_app.config["MAX_PARTY_SIZE"]),
        ]


class CheckoutForm(FlaskForm):
    order_type = SelectField("Order type", choices=[("pickup", "Pick up"), ("dine_in", "Eat in (at your table)")])
    table_number = IntegerField("Table number", validators=[Optional(), NumberRange(1, 200)])
    notes = TextAreaField("Notes for the kitchen", validators=[Optional(), Length(max=300)])
    submit = SubmitField("Place order")

    def validate(self, extra_validators=None):
        # Optional() short-circuits inline validators on empty input, so check here.
        ok = super().validate(extra_validators)
        if ok and self.order_type.data == "dine_in" and not self.table_number.data:
            self.table_number.errors = list(self.table_number.errors) + [
                "Please enter your table number for eat-in orders."]
            return False
        return ok


class CategoryForm(FlaskForm):
    name = StringField("Category name", validators=[DataRequired(), Length(2, 60)])
    display_order = IntegerField("Display order", validators=[Optional(), NumberRange(0, 999)], default=0)
    submit = SubmitField("Save category")


class MenuItemForm(FlaskForm):
    category_id = SelectField("Category", coerce=int, validators=[DataRequired()])
    name = StringField("Dish name", validators=[DataRequired(), Length(2, 100)])
    description = TextAreaField("Description", validators=[DataRequired(), Length(5, 400)])
    price = StringField("Price (£)", validators=[DataRequired(), Regexp(r"^\d{1,4}(\.\d{1,2})?$", message="Enter a price like 12.50.")])
    is_vegetarian = BooleanField("Vegetarian")
    is_vegan = BooleanField("Vegan")
    is_gluten_free = BooleanField("Gluten free")
    is_available = BooleanField("Available to order", default=True)
    submit = SubmitField("Save dish")


class TableForm(FlaskForm):
    number = IntegerField("Table number", validators=[DataRequired(), NumberRange(1, 200)])
    seats = IntegerField("Seats", validators=[DataRequired(), NumberRange(1, 20)])
    is_active = BooleanField("In service", default=True)
    submit = SubmitField("Save table")


class UserRoleForm(FlaskForm):
    role = SelectField("Role", choices=[(r, r.title()) for r in ROLES])
    submit = SubmitField("Update")


CONTACT_SUBJECTS = ["General question", "Booking help", "Allergen information", "Feedback", "Something else"]


class ContactForm(FlaskForm):
    name = StringField("Your name", validators=[DataRequired(), Length(2, 80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField("Phone (optional)", validators=[Optional(), Regexp(PHONE_RE, message="Enter a valid phone number.")])
    subject = SelectField("Subject", choices=[(s, s) for s in CONTACT_SUBJECTS], validators=[DataRequired()])
    message = TextAreaField("Message", validators=[DataRequired(), Length(10, 1000)])
    submit = SubmitField("Send message")
