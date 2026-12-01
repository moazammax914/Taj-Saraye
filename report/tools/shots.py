"""Browser tests and screenshots for the report (Playwright driving Microsoft Edge).

Run with the local server on port 5055:
  python -m flask --app wsgi seed --reset
  python -m flask --app wsgi run --port 5055
Output goes to a 'shots' folder next to this script's working directory, plus results.json.
"""
import datetime
import json
import os
import sys

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5055"
OUT = os.path.join(os.getcwd(), "shots")
os.makedirs(OUT, exist_ok=True)
results = {}
PAGES = ["/", "/menu", "/menu/desi-specials", "/about", "/contact", "/reserve", "/cart", "/auth/login", "/auth/register"]


def future(days=4):
    return (datetime.date.today() + datetime.timedelta(days=days)).isoformat()


def login(page, email, pw):
    page.goto(BASE + "/auth/login")
    page.fill("#email", email)
    page.fill("#password", pw)
    page.click("#submit")
    page.wait_for_load_state()


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)

    # ---------- anonymous desktop ----------
    ctx = browser.new_context(bypass_csp=True, viewport={"width": 1280, "height": 800})
    page = ctx.new_page()
    page.goto(BASE + "/")
    page.screenshot(path=f"{OUT}/home.png", full_page=True)
    results["nav_links_anonymous"] = [a.strip() for a in page.locator("#site-nav a").all_inner_texts()]

    page.goto(BASE + "/about")
    page.screenshot(path=f"{OUT}/about.png", full_page=True)

    page.goto(BASE + "/menu/desi-specials")
    results["category_page"] = (f"h1={page.inner_text('h1')}, dishes={page.locator('.menu-item').count()}, "
                                f"category links={page.locator('.menu-cats a').count()}")
    page.screenshot(path=f"{OUT}/menu_category.png", full_page=True)

    page.goto(BASE + "/contact")
    page.fill("#name", "Sara Khan")
    page.fill("#email", "sara@example.com")
    page.select_option("#subject", "Booking help")
    page.fill("#message", "Can you seat a party of ten on Saturday evening?")
    page.screenshot(path=f"{OUT}/contact.png", full_page=True)
    page.click("#submit")
    page.wait_for_load_state()
    results["contact_submit"] = page.inner_text(".flash")

    page.goto(BASE + "/menu")
    total_before = page.locator(".menu-item:visible").count()
    page.fill("#q", "lamb")
    shown = page.locator(".menu-item:visible").count()
    results["M-03"] = f"{total_before} dishes before, {shown} after typing 'lamb'; status text: {page.inner_text('#menu-count')}"
    page.fill("#q", "")
    page.screenshot(path=f"{OUT}/menu.png", full_page=True)

    page.locator(".add-form button").nth(5).click()
    page.wait_for_selector(".toast")
    results["M-01"] = f"badge={page.inner_text('#cart-count')}, toast shown, URL unchanged: {page.url}"
    page.locator(".add-form button").nth(9).click()
    page.goto(BASE + "/cart")
    page.screenshot(path=f"{OUT}/cart.png", full_page=True)

    page.goto(BASE + "/reserve")
    page.fill("#date", future())
    page.dispatch_event("#date", "change")
    page.wait_for_function("document.getElementById('slot-status').textContent.includes('available')")
    results["M-02"] = f"{page.inner_text('#slot-status')} ({page.locator('#time option').count()} options)"
    page.fill("#guest_name", "Priya Shah")
    page.fill("#guest_email", "priya@example.com")
    page.fill("#guest_phone", "07700 900456")
    page.screenshot(path=f"{OUT}/reserve.png", full_page=True)
    page.select_option("#time", "19:00")
    page.click("#submit")
    page.wait_for_load_state()
    results["booking_confirmation"] = page.inner_text("h1")

    page.goto(BASE + "/auth/register")
    page.fill("#password", "abc")
    s1 = page.inner_text("#pw-strength")
    page.fill("#password", "Str0ng-Passphrase!")
    s2 = page.inner_text("#pw-strength")
    results["M-05"] = f"'abc' -> {s1}; 'Str0ng-Passphrase!' -> {s2}"
    page.fill("#name", "X")
    page.fill("#email", "not-an-email")
    page.fill("#confirm", "nope")
    page.click("#submit")
    page.screenshot(path=f"{OUT}/register_errors.png", full_page=True)
    page.goto(BASE + "/auth/register")
    page.screenshot(path=f"{OUT}/register.png", full_page=True)
    page.goto(BASE + "/auth/login")
    page.screenshot(path=f"{OUT}/login.png", full_page=True)

    # ---------- customer ----------
    login(page, "customer@saffronsage-demo.com", "Customer12345")
    page.goto(BASE + "/menu")
    page.locator(".add-form button").nth(1).click()
    page.wait_for_selector(".toast")
    page.locator(".add-form button").nth(6).click()
    page.goto(BASE + "/checkout")
    hidden_pickup = page.locator("#table-field").is_hidden()
    page.select_option("#order_type", "dine_in")
    visible_dinein = page.locator("#table-field").is_visible()
    results["M-04"] = f"table field hidden for pick-up: {hidden_pickup}; visible for eat-in: {visible_dinein}"
    page.screenshot(path=f"{OUT}/checkout.png", full_page=True)
    page.select_option("#order_type", "pickup")
    page.fill("#notes", "Please no nuts")
    page.click("#submit")
    page.wait_for_load_state()
    page.screenshot(path=f"{OUT}/order_done.png", full_page=True)
    page.goto(BASE + "/account/orders")
    page.screenshot(path=f"{OUT}/my_orders.png", full_page=True)
    r = page.goto(BASE + "/admin/")
    results["rbac_customer_admin_status"] = r.status
    r2 = page.goto(BASE + "/admin/messages")
    results["rbac_customer_messages_status"] = r2.status
    ctx.close()

    # ---------- admin ----------
    ctx = browser.new_context(bypass_csp=True, viewport={"width": 1280, "height": 800})
    page = ctx.new_page()
    login(page, "admin@saffronsage-demo.com", "Admin12345")
    for name, path in [("admin_dashboard", "/admin/"), ("admin_orders", "/admin/orders"),
                       ("admin_reservations", "/admin/reservations"), ("admin_messages", "/admin/messages"),
                       ("admin_menu", "/admin/menu"), ("admin_tables", "/admin/tables"),
                       ("admin_users", "/admin/users"), ("admin_reports", "/admin/reports")]:
        page.goto(BASE + path)
        page.screenshot(path=f"{OUT}/{name}.png", full_page=True)
    page.goto(BASE + "/admin/messages")
    results["admin_messages_shows_new_message"] = "Booking help" in page.inner_text("main")
    ctx.close()

    # ---------- responsive ----------
    resp = {}
    for label, w, h in [("phone375", 375, 812), ("tablet768", 768, 1024), ("desktop1440", 1440, 900)]:
        ctx = browser.new_context(bypass_csp=True, viewport={"width": w, "height": h})
        pg = ctx.new_page()
        row = {}
        for path in PAGES:
            pg.goto(BASE + path)
            sw = pg.evaluate("document.documentElement.scrollWidth")
            row[path] = "no horizontal scroll" if sw <= w else f"OVERFLOW scrollWidth={sw}"
        if w == 375:
            pg.goto(BASE + "/")
            pg.screenshot(path=f"{OUT}/mobile_home.png")
            pg.click(".nav-toggle")
            pg.screenshot(path=f"{OUT}/mobile_nav_open.png")
            pg.goto(BASE + "/menu/desi-specials")
            pg.screenshot(path=f"{OUT}/mobile_category.png")
            pg.goto(BASE + "/contact")
            pg.screenshot(path=f"{OUT}/mobile_contact.png")
        resp[label] = row
        ctx.close()
    ctx = browser.new_context(bypass_csp=True, viewport={"width": 375, "height": 812})
    pg = ctx.new_page()
    login(pg, "admin@saffronsage-demo.com", "Admin12345")
    pg.goto(BASE + "/admin/orders")
    sw = pg.evaluate("document.documentElement.scrollWidth")
    resp["phone375"]["/admin/orders"] = "no horizontal scroll" if sw <= 375 else f"OVERFLOW scrollWidth={sw}"
    pg.screenshot(path=f"{OUT}/mobile_admin_orders.png")
    ctx.close()
    results["M-07_M-08"] = resp

    # ---------- keyboard ----------
    ctx = browser.new_context(bypass_csp=True, viewport={"width": 1280, "height": 800})
    pg = ctx.new_page()
    pg.goto(BASE + "/menu")
    pg.keyboard.press("Tab")
    first = pg.evaluate("document.activeElement.className + ' | ' + document.activeElement.textContent.trim()")
    pg.keyboard.press("Enter")
    after = pg.evaluate("location.hash")
    stops = []
    pg.goto(BASE + "/auth/login")
    for _ in range(14):
        pg.keyboard.press("Tab")
        stops.append(pg.evaluate("""(() => { const e=document.activeElement; const cs=getComputedStyle(e);
            return (e.tagName+':'+(e.id||e.textContent.trim().slice(0,18)))+' outline='+cs.outlineStyle+' '+cs.outlineWidth; })()"""))
    results["M-09"] = {"first_tab_stop_menu_page": first, "enter_on_skip_link_hash": after, "login_page_tab_order": stops}

    audit = {}
    for path in PAGES:
        pg.goto(BASE + path)
        audit[path] = pg.evaluate("""(() => {
          const unlabeled=[...document.querySelectorAll('input:not([type=hidden]):not([type=submit]),select,textarea')]
            .filter(e=>!(e.labels&&e.labels.length)&&!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby')).length;
          return {unlabelled_controls:unlabeled,h1_count:document.querySelectorAll('h1').length,
            images_without_alt:[...document.querySelectorAll('img')].filter(i=>!i.hasAttribute('alt')).length,
            html_lang:document.documentElement.lang,
            landmarks_present:['header','nav','main','footer'].every(t=>document.querySelector(t))};
        })()""")
    results["M-10"] = audit
    ctx.close()

    # ---------- no JavaScript ----------
    ctx = browser.new_context(bypass_csp=True, viewport={"width": 1280, "height": 800}, java_script_enabled=False)
    pg = ctx.new_page()
    pg.goto(BASE + "/menu")
    pg.locator(".add-form button").nth(0).click()
    pg.wait_for_load_state()
    msg = pg.inner_text(".flash") if pg.locator(".flash").count() else "no flash"
    pg.goto(BASE + "/cart")
    has_item = pg.locator("table.data-table").count() > 0
    pg.goto(BASE + "/contact")
    pg.fill("#name", "No Script")
    pg.fill("#email", "noscript@example.com")
    pg.fill("#message", "Sent with JavaScript switched off.")
    pg.click("#submit")
    pg.wait_for_load_state()
    contact_msg = pg.inner_text(".flash") if pg.locator(".flash").count() else "no flash"
    pg.goto(BASE + "/reserve")
    pg.fill("#date", future(5))
    pg.select_option("#time", "18:30")
    pg.fill("#guest_name", "No Script")
    pg.fill("#guest_email", "noscript@example.com")
    pg.fill("#guest_phone", "07700 900789")
    pg.click("#submit")
    pg.wait_for_load_state()
    results["M-12"] = (f"add-to-order flash: '{msg}'; item in basket: {has_item}; contact form: '{contact_msg}'; "
                       f"booking result: {pg.inner_text('h1')}")
    ctx.close()
    browser.close()

json.dump(results, open("results.json", "w"), indent=2)
print(json.dumps(results, indent=2))
