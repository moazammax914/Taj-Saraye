# Test Plan: Taj Saraye Restaurant Management System

**Approach:** automated tests (pytest, in-memory SQLite) cover back-end logic, security and access control;
a manual checklist, run in Microsoft Edge with Playwright, covers the front end (responsive layout,
accessibility, JavaScript behaviour). Automated IDs (`TC-xx`) match the function names in `tests/test_app.py`
(TC-01 to TC-39) and `tests/test_pages.py` (TC-40 to TC-47).

**Automated run:** `python -m pytest -v` gives **47 passed, 0 failed** (Python 3.14, Flask 3.1, SQLAlchemy 2.1).
Defects found and fixed during testing are listed at the bottom.

## 1. Automated tests

| ID | Area | Test case | Expected result | Result |
|---|---|---|---|---|
| TC-01 | Public | Home and menu load; sold-out dishes hidden | 200; "Sold Out Dish" absent | Pass |
| TC-02 | Menu | Search "lamb"; vegan filter | Only matching dishes shown | Pass |
| TC-03 | Errors | Request unknown URL | Friendly 404 page | Pass |
| TC-04 | Auth | Sign up with valid details | Account created, role = customer, password hashed | Pass |
| TC-05 | Auth | Sign up with bad email, short password, duplicate email | Validation errors, no account | Pass |
| TC-06 | Auth | Log in then log out | Welcome message; logout confirmation | Pass |
| TC-07 | Auth | Wrong password / unknown user | Same generic error (no enumeration) | Pass |
| TC-08 | Auth | Disabled account tries to log in | Login refused | Pass |
| TC-09 | Security | `?next=https://evil...` after login | Not redirected off-site | Pass |
| TC-10 | Cart | Add same dish twice | Total 49.00 (2 x 24.50) | Pass |
| TC-11 | Cart | Add via fetch/JSON endpoint | JSON `count` = 1 | Pass |
| TC-12 | Cart | Add unavailable dish | 404, not added | Pass |
| TC-13 | Cart | Update quantity; set to 0 | Quantity changes; item removed | Pass |
| TC-14 | Orders | Checkout while logged out | Redirect to login | Pass |
| TC-15 | Orders | Place pick-up order end-to-end | Order saved (total, lines, status "placed"); cart cleared | Pass |
| TC-16 | Orders | Eat-in order without table number | Validation error, no order | Pass |
| TC-17 | Access | Customer opens another customer's order | 404 | Pass |
| TC-18 | Security | Tamper with price/total in POST | Server total unchanged (24.50) | Pass |
| TC-19 | Booking | Guest books a table | Reservation confirmed, suitable table assigned | Pass |
| TC-20 | Booking | Book a date in the past | Rejected with message | Pass |
| TC-21 | Booking | Party size 50 | Validation error | Pass |
| TC-22 | Booking | Book more parties than tables at same time | Third booking refused (no double-booking) | Pass |
| TC-23 | Booking | Availability API (valid + invalid input) | Slots list; booked slot removed; 400 on bad input | Pass |
| TC-24 | Booking | Customer cancels own booking | Status = cancelled | Pass |
| TC-25 | Booking | Cancelled booking frees the table | New booking accepted | Pass |
| TC-26 | RBAC | Anonymous opens `/admin/` | Redirect to login | Pass |
| TC-27 | RBAC | Customer opens back office | 403 | Pass |
| TC-28 | RBAC | Staff opens orders/reservations; menu and users | 200; 403 for admin-only pages | Pass |
| TC-29 | Staff | Update order status; invalid status | Saved; 400 for invalid | Pass |
| TC-30 | Admin CRUD | Create, edit, toggle, delete dish | Each change persisted (price stored in pence) | Pass |
| TC-31 | Admin CRUD | Invalid price "abc" | Validation message | Pass |
| TC-32 | Admin | Admin changes own role / another user's role | Own role blocked; other allowed | Pass |
| TC-33 | Admin CRUD | Delete category that has dishes | Refused with message | Pass |
| TC-34 | Admin CRUD | Add table; duplicate number | Duplicate refused | Pass |
| TC-35 | Reports | Open sales report | 200 | Pass |
| TC-36 | Security | Response headers | CSP, X-Frame-Options, nosniff present | Pass |
| TC-37 | Security | POST without CSRF token (CSRF enabled) | 400 | Pass |
| TC-38 | Security | `<script>` in booking notes viewed by staff | Escaped, not executed | Pass |
| TC-39 | Security | SQL-injection string in menu search | Harmless; site still works | Pass |
| TC-40 | Pages | About and Contact pages load | 200; phone number shown on Contact | Pass |
| TC-41 | Contact | Submit a valid contact message | Message saved, unread, success notice | Pass |
| TC-42 | Contact | Submit invalid contact form | Validation errors, nothing saved | Pass |
| TC-43 | Menu | Category page and unknown category | Category dishes shown; unknown slug gives 404 | Pass |
| TC-44 | Menu | Category slug generation | "Kids' Menu" gives kids-menu | Pass |
| TC-45 | RBAC | Customer opens Messages page | 403 | Pass |
| TC-46 | Staff | Staff reads a message and marks it read | Message listed; flag saved | Pass |
| TC-47 | Seed | Run add-missing-menu twice | First run adds dishes, second adds none, no duplicate category | Pass |

## 2. Manual / browser tests (Microsoft Edge, local build, run with Playwright)

| ID | Area | Steps | Observed result | Result |
|---|---|---|---|---|
| M-01 | JS | Menu page, click **Add** | Basket badge changed to 1, toast shown, URL unchanged | Pass |
| M-02 | JS | Booking page, choose a date | "20 times available." and 20 options in the time list | Pass |
| M-03 | JS | Menu, type "lamb" in search | 30 dishes before, 2 after, count text updated | Pass |
| M-04 | JS | Checkout, switch order type | Table-number field hidden for pick-up, shown for eat-in | Pass |
| M-05 | JS | Sign up, type a password | "abc" read very weak, a long passphrase read strong | Pass |
| M-06 | Pages | Open Desi Specials page; send a contact message | Category page showed 5 dishes and 8 category links; message confirmed; staff Messages page listed it | Pass |
| M-07 | Responsive | 375 px wide, 10 pages | No horizontal scroll; nav behind a Menu button; tables stack | Pass |
| M-08 | Responsive | 768 px and 1440 px, 9 pages each | No horizontal scroll | Pass |
| M-09 | Keyboard | Tab through menu and login pages | First stop is the skip link, Enter moves to main; every login-page stop shows a 3 px outline | Pass |
| M-10 | Structure | Script audit of 9 pages | 0 unlabelled controls, 1 h1, lang set, landmarks present | Pass |
| M-11 | Contrast | WCAG formula on key colour pairs | Text pairs 5.3 to 13.3 : 1; input border 3.8 : 1 | Pass |
| M-12 | No-JS | JavaScript disabled | Add to basket, basket, contact form and booking all worked | Pass |
| M-13 | Live site | Re-run on the public URL after each deployment | See report Table 6 | To repeat after redeploying |
| M-14 | Browsers / AT | Firefox, Safari, screen reader | Not tested | Not done |

## 3. Defects found and fixed during testing

| # | Defect | Cause | Fix |
|---|---|---|---|
| D-1 | Eat-in order accepted without a table number (caught by TC-16) | `Optional()` stops inline validators on empty input | Cross-field check moved to `CheckoutForm.validate()` |
| D-2 | Valid accounts could not sign up or log in with `.test` addresses | `email-validator` rejects reserved domains | Test addresses use valid-format domains |
| D-3 | Tests leaked the logged-in user between clients | App context kept open by the fixture; Flask-Login caches user on `g` | Fixture no longer yields inside an app context |
| D-4 | Deprecation warning for `datetime.utcnow()` | Python 3.12+ deprecation | Replaced with a timezone-aware helper |
| D-5 | Playwright's wait function blocked in the test browser | Strict Content-Security-Policy forbids `eval` | CSP bypass enabled in the test browser only; policy unchanged on the site |
| D-6 | Category chip for the open page was not highlighted | CSS only styled `aria-current="true"` | Added a rule for `aria-current="page"` |
