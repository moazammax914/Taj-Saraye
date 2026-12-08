# Taj Saraye: Restaurant Management System (Flask)

Database-driven web application for UCB *Web Engineering (2221)*. Customers browse the menu by category, order for
pick-up or eat-in and book tables. Staff run the kitchen queue, bookings and contact messages. Managers maintain the
menu, tables and users and see sales reports.

## Pages
Eight main pages: **Home, Menu, Book a table, About, Contact, Basket, Log in, Sign up.**
The menu also has a page per category (Starters, Mains, Desi Specials, Sides, Desserts, Drinks, Kids' Menu).
After login: checkout, order history, my bookings. Staff and managers also get the back office.

## Tech stack
| Layer | Choice |
|---|---|
| Back end | Python 3.10+, Flask (application factory + blueprints) |
| Database | SQLite via Flask-SQLAlchemy (swap to PostgreSQL by setting `DATABASE_URL`) |
| Auth / sessions | Flask-Login (signed, HttpOnly session cookie), Werkzeug password hashing |
| Forms / security | Flask-WTF (server-side validation + CSRF on every POST) |
| Front end | Jinja2, semantic HTML5, hand-written responsive CSS, vanilla JavaScript (fetch API) |
| Tests | pytest (47 automated tests) |
| Deployment | gunicorn + `Procfile` / `render.yaml`, or PythonAnywhere |

## Run locally (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m flask --app wsgi seed --reset      # demo data
.\.venv\Scripts\python -m flask --app wsgi run                # http://127.0.0.1:5000
```
macOS/Linux: `source .venv/bin/activate` then the same `flask` commands.

### Demo accounts (created by the seed command, local use only)
| Role | Email | Password |
|---|---|---|
| Manager (admin) | admin@saffronsage-demo.com | Admin12345 |
| Staff | staff@saffronsage-demo.com | Staff12345 |
| Customer | customer@saffronsage-demo.com | Customer12345 |

Override with `SEED_ADMIN_PASSWORD`, `SEED_STAFF_PASSWORD`, `SEED_CUSTOMER_PASSWORD` before seeding any
public deployment.

## Run the tests
```powershell
.\.venv\Scripts\python -m pytest -v
```

## Restaurant details and settings
Name, address, phone and currency symbol are set in `config.py` (`RESTAURANT_NAME`, `RESTAURANT_ADDRESS`,
`RESTAURANT_PHONE`, `CURRENCY_SYMBOL`). Prices are shown in pounds; change `CURRENCY_SYMBOL` to switch.

## Features by role
* **Visitor**: home, searchable and filterable menu with category pages (vegetarian / vegan / gluten-free tags), table booking with live availability, basket, About, Contact form.
* **Customer**: sign up and log in, checkout (pick-up or eat-in), order history, view and cancel own bookings.
* **Staff**: dashboard, kitchen queue, update order status, manage reservations, read contact messages.
* **Admin**: everything above plus full CRUD for menu items, categories and tables; user roles and disabling accounts; 7-day sales report and best sellers.

## Project layout
```
app/__init__.py   application factory, error pages, security headers, CLI (seed, seed-extras)
app/models.py     User, Category, MenuItem, DiningTable, Reservation, Order, OrderLine, ContactMessage
app/auth.py       sign up / login / logout
app/main.py       public pages, menu categories, cart, checkout, reservations, contact, JSON availability API
app/admin.py      staff + manager back office (role protected)
app/services.py   booking-clash logic, cart and order creation (unit-testable business logic)
app/forms.py      WTForms validation
app/security.py   role decorators, safe-redirect check
app/templates/    Jinja2 templates      app/static/  css + js
tests/            pytest suite          TEST_PLAN.md  test plan + results
```

## Security measures
* Passwords hashed (never stored in plain text); generic login error (no account enumeration); session reset on login (fixation).
* CSRF tokens on all state-changing requests (including fetch calls via `X-CSRFToken`).
* Role-based access control on every back-office route (403 for wrong role, redirect for anonymous); logout is POST-only.
* ORM parameterised queries (SQL injection), Jinja auto-escaping (XSS), strict Content-Security-Policy (no inline JS/CSS), `X-Frame-Options`, `nosniff`, `Referrer-Policy`.
* Server-side prices and totals; order lines snapshot name and price.
* Open-redirect protection on `?next=`; cookies `HttpOnly`, `SameSite=Lax`, `Secure` in production; secrets via environment variables.

## Updating an existing PythonAnywhere deployment
1. Upload the new zip, unzip it over the project folder in a Bash console, then fix permissions (zips made on Windows lose them):
   ```bash
   find ~/restaurent -type d -exec chmod 755 {} +
   find ~/restaurent -type f -exec chmod 644 {} +
   ```
2. Add the new categories to the live database without touching users or orders (new tables such as `contact_messages` are created automatically on start):
   ```bash
   cd ~/restaurent && source ~/.virtualenvs/venv/bin/activate
   FLASK_APP=wsgi flask seed-extras
   ```
3. Web tab: confirm the `/static/` mapping, switch on **Force HTTPS**, then press **Reload**.

## Deploying elsewhere (Render example)
1. Push this folder to a GitHub repository.
2. Render: *New + > Blueprint* (reads `render.yaml`) or *Web Service* with build `pip install -r requirements.txt`, start `gunicorn wsgi:app`.
3. Set env vars: `FLASK_ENV=production`, `SECRET_KEY` (long random), `AUTO_SEED=1`, and the three `SEED_*_PASSWORD` values.

> Free hosts with an ephemeral disk reset SQLite data on redeploy. For persistent data attach a free PostgreSQL
> database and set `DATABASE_URL` (add `psycopg2-binary` to `requirements.txt`). PythonAnywhere's free tier keeps SQLite files.
