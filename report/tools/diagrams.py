"""Greyscale diagrams for the report (matplotlib).

Figure 3 is a UML 2.5 use case diagram and Figure 8 is a UML 2.5 class diagram.
Run from any folder; PNG files are written to ./diagrams
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

plt.rcParams["font.family"] = "Arial"
OUT = os.path.join(os.getcwd(), "diagrams")
os.makedirs(OUT, exist_ok=True)
LINE = "#222222"
SHADE = {"public": "#ffffff", "customer": "#e6e6e6", "staff": "#c4c4c4", "admin": "#8f8f8f"}


def box(ax, x, y, w, h, text, fc="#ffffff", ec=LINE, fs=9, bold=False, lw=1.2, ha="center", va="center", r=0.08):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))
    tx = x + w / 2 if ha == "center" else x + 0.12
    ax.text(tx, y + h / 2, text, ha=ha, va=va, fontsize=fs, fontweight="bold" if bold else "normal", color="#111111")


def arrow(ax, x1, y1, x2, y2, style="-|>", lw=1.2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=LINE, lw=lw, shrinkA=0, shrinkB=0))


# ------------------------------------------------------------------ Figure 1: site map
def sitemap():
    fig, ax = plt.subplots(figsize=(12.5, 7.4))
    ax.set_xlim(0, 27.6); ax.set_ylim(0, 14.6); ax.axis("off")
    box(ax, 12.3, 13.0, 3.0, 0.9, "Home", fc=SHADE["public"], bold=True, fs=11)
    top = [
        ("Menu", "public", [("Category\npages (7)", "public"), ("Search and\ndietary filter", "public")]),
        ("Book a table", "public", [("Booking\nconfirmation", "public")]),
        ("About", "public", []),
        ("Contact", "public", [("Message sent", "public")]),
        ("Basket", "public", [("Checkout\n(login needed)", "customer"), ("Order\nconfirmation", "customer")]),
        ("Log in", "public", []),
        ("Sign up", "public", []),
        ("My account", "customer", [("My orders", "customer"), ("Order detail", "customer"), ("My bookings", "customer")]),
        ("Back office", "staff", [("Dashboard", "staff"), ("Orders", "staff"), ("Reservations", "staff"), ("Messages", "staff"),
                                   ("Menu items and\ncategories", "admin"), ("Tables", "admin"), ("Users and roles", "admin"), ("Sales reports", "admin")]),
    ]
    W = 2.8
    for i, (label, kind, kids) in enumerate(top):
        x = 0.2 + i * 3.04
        box(ax, x, 10.6, W, 0.9, label, fc=SHADE[kind], bold=True, fs=9.5)
        arrow(ax, 13.8, 13.0, x + W / 2, 11.5, style="-", lw=1)
        y = 9.2
        for text, k in kids:
            box(ax, x + 0.3, y, W - 0.4, 0.75, text, fc=SHADE[k], fs=7.6)
            ax.plot([x + 0.12, x + 0.3], [y + 0.37, y + 0.37], color=LINE, lw=0.9)
            ax.plot([x + 0.12, x + 0.12], [10.6, y + 0.37], color=LINE, lw=0.9)
            y -= 1.0
    box(ax, 0.2, 0.3, 3.6, 1.0, "Error pages\n400, 403, 404, 500", fc="#eeeeee", fs=8.2)
    lx = 6.0
    for name, key in [("Public", "public"), ("Logged-in customer", "customer"), ("Staff and manager", "staff"), ("Manager only", "admin")]:
        ax.add_patch(Rectangle((lx, 0.55), 0.4, 0.4, fc=SHADE[key], ec=LINE))
        ax.text(lx + 0.55, 0.75, name, va="center", fontsize=8.5)
        lx += 4.4
    fig.savefig(f"{OUT}/sitemap.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ Figure 3: UML 2.5 use case diagram
def actor(ax, x, y, name):
    ax.add_patch(Circle((x, y + 0.75), 0.18, fc="white", ec="black", lw=1.3))
    ax.plot([x, x], [y + 0.57, y + 0.1], color="black", lw=1.3)
    ax.plot([x - 0.3, x + 0.3], [y + 0.4, y + 0.4], color="black", lw=1.3)
    ax.plot([x, x - 0.25], [y + 0.1, y - 0.3], color="black", lw=1.3)
    ax.plot([x, x + 0.25], [y + 0.1, y - 0.3], color="black", lw=1.3)
    ax.text(x, y - 0.62, name, ha="center", fontsize=10)


def usecase(ax, x, y, text, w, h=0.78):
    ax.add_patch(Ellipse((x, y), w, h, fc="white", ec="black", lw=1.2))
    ax.text(x, y, text, ha="center", va="center", fontsize=8.6)


def usecase_diagram():
    """UML 2.5: subject boundary, actors outside, associations, actor generalisation (closed hollow
    triangle on the general actor), <<include>> and <<extend>> as dashed arrows with open heads."""
    fig, ax = plt.subplots(figsize=(11.5, 7.4))
    ax.set_xlim(0, 18.4); ax.set_ylim(0.2, 10.7); ax.axis("off")
    ax.add_patch(Rectangle((2.7, 0.5), 12.9, 9.8, fc="white", ec="black", lw=1.5))
    ax.text(2.95, 10.0, "Restaurant management system", ha="left", va="center", fontsize=10, fontweight="bold")

    uc = {
        "Browse the menu": (5.0, 9.0), "Search and filter dishes": (9.6, 9.0),
        "Book a table": (5.0, 7.7), "Check availability": (9.6, 7.7),
        "Register an account": (5.0, 5.0), "Log in": (9.6, 5.9), "Send a message": (5.0, 4.0),
        "Place an order": (5.0, 2.9), "View order history": (5.0, 2.0), "Cancel own booking": (5.0, 1.1),
        "Update order status": (13.5, 9.0), "Manage reservations": (13.5, 8.0), "Read messages": (13.5, 7.0),
        "Manage menu items": (13.5, 4.6), "Manage tables": (13.5, 3.7),
        "Manage users and roles": (13.5, 2.8), "View sales report": (13.5, 1.9),
    }
    half = {5.0: 1.75, 9.6: 1.55, 13.5: 1.7}
    for name, (x, y) in uc.items():
        usecase(ax, x, y, name, w=half[x] * 2)

    actors = {"Visitor": (1.3, 6.4), "Customer": (1.3, 1.5), "Staff": (17.1, 8.0), "Manager": (17.1, 3.0)}
    for n, (x, y) in actors.items():
        actor(ax, x, y, n)

    def assoc(a, uname, side):
        ax0, ay0 = actors[a]
        ux, uy = uc[uname]
        if side == "L":
            ax.plot([ax0 + 0.3, ux - half[ux]], [ay0 + 0.4, uy], color="black", lw=1.0)
        else:
            ax.plot([ax0 - 0.3, ux + half[ux]], [ay0 + 0.4, uy], color="black", lw=1.0)

    for u in ["Browse the menu", "Book a table", "Register an account", "Log in", "Send a message"]:
        assoc("Visitor", u, "L")
    for u in ["Place an order", "View order history", "Cancel own booking"]:
        assoc("Customer", u, "L")
    for u in ["Update order status", "Manage reservations", "Read messages"]:
        assoc("Staff", u, "R")
    # Staff to "Log in": a bent association line routed outside the boundary so it crosses no use case
    sx, sy = actors["Staff"]
    lx_, ly_ = uc["Log in"]
    ax.plot([sx - 0.3, 16.1, 16.1, lx_ + half[lx_]], [sy + 0.4, sy + 0.4, ly_, ly_], color="black", lw=1.0)
    for u in ["Manage menu items", "Manage tables", "Manage users and roles", "View sales report"]:
        assoc("Manager", u, "R")

    def dashed(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", color="black", lw=1.1, linestyle=(0, (4, 3)), shrinkA=0, shrinkB=0))

    dashed(9.6 - 1.55, 9.0, 5.0 + 1.75, 9.0)        # <<extend>>: extending use case -> extended use case
    ax.text(7.4, 9.22, "«extend»", ha="center", fontsize=8.2, style="italic")
    dashed(5.0 + 1.75, 7.7, 9.6 - 1.55, 7.7)        # <<include>>: base use case -> included use case
    ax.text(7.4, 7.92, "«include»", ha="center", fontsize=8.2, style="italic")

    for (x, y_specific, y_general) in [(1.3, 1.5, 6.4), (17.1, 3.0, 8.0)]:
        tip = y_general - 1.05
        ax.plot([x, x], [y_specific + 1.0, tip - 0.3], color="black", lw=1.3)
        ax.add_patch(Polygon([[x - 0.2, tip - 0.3], [x + 0.2, tip - 0.3], [x, tip]], closed=True, fc="white", ec="black", lw=1.3))
    fig.savefig(f"{OUT}/usecase.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ Figure 4: architecture
def architecture():
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    ax.set_xlim(0, 21); ax.set_ylim(0, 11); ax.axis("off")
    box(ax, 0.3, 8.2, 20.4, 2.4, "", fc="#f7f7f7", ec=LINE, lw=1.5)
    ax.text(0.6, 10.25, "Browser (client)", fontsize=9.5, fontweight="bold")
    for i, t in enumerate(["Semantic HTML5\n(Jinja2 output)", "CSS\n(responsive, mobile first)", "JavaScript (fetch API)\nbasket, availability, search"]):
        box(ax, 1.0 + i * 6.5, 8.5, 6.0, 1.3, t, fc="white", fs=8.8)
    arrow(ax, 10.5, 8.2, 10.5, 7.4, style="<|-|>")
    ax.text(10.8, 7.8, "HTTPS requests / HTML and JSON responses", fontsize=8.3, va="center")
    box(ax, 0.3, 3.0, 20.4, 4.3, "", fc="#ececec", ec=LINE, lw=1.5)
    ax.text(0.6, 6.95, "Flask application (WSGI, PythonAnywhere)", fontsize=9.5, fontweight="bold")
    box(ax, 1.0, 5.2, 4.6, 1.3, "Routes (blueprints)\nmain / auth / admin", fs=8.6)
    box(ax, 6.0, 5.2, 4.2, 1.3, "Forms (WTForms)\nvalidation + CSRF", fs=8.6)
    box(ax, 10.6, 5.2, 4.6, 1.3, "Security layer\nroles, headers, sessions", fs=8.6)
    box(ax, 15.6, 5.2, 4.6, 1.3, "Services\nbooking, basket, orders", fs=8.6)
    box(ax, 1.0, 3.3, 9.2, 1.2, "Models (Flask-SQLAlchemy ORM)", fs=8.8)
    box(ax, 10.6, 3.3, 9.6, 1.2, "Templates (Jinja2) and static files", fs=8.8)
    arrow(ax, 5.6, 3.0, 5.6, 2.1)
    box(ax, 0.3, 0.5, 20.4, 1.6, "", fc="#f7f7f7", ec=LINE, lw=1.5)
    ax.text(0.6, 1.75, "Data layer", fontsize=9.5, fontweight="bold")
    box(ax, 3.5, 0.75, 6.5, 0.9, "SQLite database file (8 tables)", fs=8.8)
    box(ax, 11.0, 0.75, 8.0, 0.9, "PostgreSQL possible via DATABASE_URL", fs=8.8, fc="#ffffff")
    fig.savefig(f"{OUT}/architecture.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ Figure 8: UML 2.5 class diagram
def class_diagram():
    fig, ax = plt.subplots(figsize=(11.5, 8.6))
    ax.set_xlim(0, 24); ax.set_ylim(-3.4, 13.2); ax.axis("off")

    def cls(x, ytop, name, attrs, w):
        h = 0.75 + 0.42 * len(attrs) + 0.15
        ax.add_patch(Rectangle((x, ytop - h), w, h, fc="white", ec="black", lw=1.3))
        ax.plot([x, x + w], [ytop - 0.75, ytop - 0.75], color="black", lw=1.3)
        ax.text(x + w / 2, ytop - 0.38, name, ha="center", va="center", fontsize=10, fontweight="bold")
        for i, a in enumerate(attrs):
            ax.text(x + 0.18, ytop - 0.75 - 0.42 * (i + 0.75), a, fontsize=8.2, va="center")
        return dict(x=x, y=ytop, w=w, h=h, bottom=ytop - h, right=x + w)

    U = cls(0.3, 12.8, "User", ["+ id : Integer", "+ name : String", "+ email : String {unique}", "+ phone : String [0..1]",
                                  "+ password_hash : String", "+ role : String", "+ is_active_account : Boolean", "+ created_at : DateTime"], 6.4)
    O = cls(9.4, 12.8, "Order", ["+ id : Integer", "+ order_type : String", "+ table_number : Integer [0..1]", "+ status : String",
                                   "+ notes : String [0..1]", "+ total_pence : Integer", "+ created_at : DateTime"], 5.6)
    L = cls(17.7, 12.8, "OrderLine", ["+ id : Integer", "+ item_name : String", "+ unit_price_pence : Integer", "+ quantity : Integer"], 5.9)
    R = cls(0.3, 6.0, "Reservation", ["+ id : Integer", "+ guest_name : String", "+ guest_email : String", "+ guest_phone : String",
                                       "+ party_size : Integer", "+ starts_at : DateTime", "+ notes : String [0..1]", "+ status : String", "+ created_at : DateTime"], 6.4)
    T = cls(9.4, 5.4, "DiningTable", ["+ id : Integer", "+ number : Integer {unique}", "+ seats : Integer", "+ is_active : Boolean"], 5.6)
    cls(9.4, 1.6, "ContactMessage", ["+ id : Integer", "+ name : String", "+ email : String", "+ phone : String [0..1]", "+ subject : String",
                                      "+ message : String", "+ is_read : Boolean", "+ created_at : DateTime"], 5.6)
    M = cls(17.7, 8.3, "MenuItem", ["+ id : Integer", "+ name : String", "+ description : String", "+ price_pence : Integer",
                                     "+ is_vegetarian : Boolean", "+ is_vegan : Boolean", "+ is_gluten_free : Boolean", "+ is_available : Boolean"], 5.9)
    C = cls(17.7, 1.0, "Category", ["+ id : Integer", "+ name : String {unique}", "+ display_order : Integer"], 5.9)

    def line(x1, y1, x2, y2):
        ax.plot([x1, x2], [y1, y2], color="black", lw=1.2)

    def diamond(x, y, direction):
        s = 0.28
        pts = {"r": [(x, y), (x + s, y + s / 1.4), (x + 2 * s, y), (x + s, y - s / 1.4)],
               "u": [(x, y), (x + s / 1.4, y + s), (x, y + 2 * s), (x - s / 1.4, y + s)]}[direction]
        ax.add_patch(Polygon(pts, closed=True, fc="black", ec="black"))

    def t(x, y, s, ha="center", va="center", size=8.4):
        ax.text(x, y, s, ha=ha, va=va, fontsize=size)

    yh = 11.0
    line(U["right"], yh, O["x"], yh)
    t(U["right"] + 0.25, yh + 0.3, "1", "left"); t(O["x"] - 0.25, yh + 0.3, "0..*", "right"); t((U["right"] + O["x"]) / 2, yh - 0.35, "places")
    line(O["right"], yh, L["x"], yh)
    diamond(O["right"], yh, "r")
    t(O["right"] + 0.65, yh + 0.45, "1", "left"); t(L["x"] - 0.2, yh + 0.3, "1..*", "right"); t((O["right"] + L["x"]) / 2 + 0.2, yh - 0.35, "contains")
    xv = 2.2
    line(xv, U["bottom"], xv, R["y"])
    t(xv + 0.2, U["bottom"] - 0.35, "0..1", "left"); t(xv + 0.2, R["y"] + 0.35, "0..*", "left"); t(xv + 0.2, (U["bottom"] + R["y"]) / 2, "makes", "left")
    yy = R["y"] - 1.9
    line(R["right"], yy, T["x"], yy)
    t(R["right"] + 0.2, yy + 0.3, "0..*", "left"); t(T["x"] - 0.2, yy + 0.3, "0..1", "right"); t((R["right"] + T["x"]) / 2, yy - 0.35, "assigned to")
    xm = 20.65
    line(xm, L["bottom"], xm, M["y"])
    t(xm + 0.2, L["bottom"] - 0.35, "0..*", "left"); t(xm + 0.2, M["y"] + 0.35, "0..1", "left"); t(xm + 0.2, (L["bottom"] + M["y"]) / 2, "refers to", "left")
    line(xm, M["bottom"], xm, C["y"])
    diamond(xm, C["y"], "u")
    t(xm + 0.25, C["y"] + 0.85, "1", "left"); t(xm + 0.2, M["bottom"] - 0.35, "0..*", "left"); t(xm + 0.2, (M["bottom"] + C["y"]) / 2, "groups", "left")
    fig.savefig(f"{OUT}/class_diagram.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ Figure 2: wireframes
def frame(ax, title, w=10, h=14):
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), w, h, fc="white", ec="#222222", lw=1.6))
    ax.add_patch(Rectangle((0, h - 1.0), w, 1.0, fc="#d9d9d9", ec="#222222", lw=1.0))
    ax.text(0.3, h - 0.5, "Taj Saraye", va="center", fontsize=8, fontweight="bold")
    for i, n in enumerate(["Menu", "Book", "About", "Contact", "Log in"]):
        ax.text(3.6 + i * 1.35, h - 0.5, n, va="center", ha="center", fontsize=6.2)
    ax.set_title(title, fontsize=9.5, fontweight="bold", pad=6)


def wb(ax, x, y, w, h, label="", fs=7, fc="#f0f0f0", dashed=False):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec="#555555", lw=1.0, ls="--" if dashed else "-"))
    if label:
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs, color="#222222")


def wireframes():
    fig, grid = plt.subplots(2, 2, figsize=(9.4, 13.4))
    axes = grid.flatten()
    ax = axes[0]; frame(ax, "Home")
    wb(ax, 0.4, 8.0, 9.2, 4.6, "Hero headline\nshort intro text", fs=7.5)
    wb(ax, 0.9, 8.4, 2.6, 0.9, "Book a table", fc="#cfcfcf", fs=6.5)
    wb(ax, 3.9, 8.4, 2.6, 0.9, "Explore menu", fc="white", fs=6.5)
    ax.text(0.4, 7.4, "Browse by category", fontsize=7.5, fontweight="bold")
    for i in range(4):
        wb(ax, 0.4 + i * 2.35, 5.9, 2.2, 1.2, "Category", fs=6.2)
    ax.text(0.4, 5.3, "Chef's signatures", fontsize=7.5, fontweight="bold")
    for i in range(3):
        wb(ax, 0.4 + i * 3.1, 3.0, 2.9, 2.0, "Dish\nprice", fs=6.5)
    wb(ax, 0.0, 0.0, 10, 1.1, "Footer: address, hours, phone, contact link", fc="#d9d9d9", fs=6.5)
    ax = axes[1]; frame(ax, "Menu (category page)")
    ax.text(0.4, 12.4, "Desi Specials", fontsize=9, fontweight="bold")
    wb(ax, 0.4, 11.1, 9.2, 0.8, "All dishes | Starters | Mains | Desi Specials | Sides ...", fs=6.3, fc="white")
    wb(ax, 0.4, 9.6, 3.8, 1.0, "Search box", fs=6.5, fc="white")
    wb(ax, 4.4, 9.6, 3.0, 1.0, "Diet filter", fs=6.5, fc="white")
    wb(ax, 7.6, 9.6, 2.0, 1.0, "Apply", fs=6.5, fc="#cfcfcf")
    ax.text(0.4, 9.0, "Showing N dishes   (V) (VG) (GF) legend", fontsize=6.3)
    y = 8.6
    for _ in range(5):
        wb(ax, 0.4, y - 1.2, 9.2, 1.2, "", fc="white", dashed=True)
        ax.text(0.6, y - 0.4, "Dish name  (tags)", fontsize=6.5, fontweight="bold")
        ax.text(0.6, y - 0.9, "Short description", fontsize=6)
        wb(ax, 7.6, y - 1.0, 1.8, 0.8, "Add", fs=6.3, fc="#cfcfcf")
        ax.text(6.4, y - 0.4, "£0.00", fontsize=6.5)
        y -= 1.4
    ax = axes[2]; frame(ax, "Book a table")
    ax.text(0.4, 12.4, "Book a table", fontsize=9, fontweight="bold")
    wb(ax, 0.4, 10.4, 4.4, 1.2, "Date", fs=7, fc="white")
    wb(ax, 5.2, 10.4, 4.4, 1.2, "Party size", fs=7, fc="white")
    wb(ax, 0.4, 8.7, 9.2, 1.2, "Time (only free slots, loaded with JavaScript)", fs=6.5, fc="white")
    ax.text(0.4, 8.2, "20 times available.", fontsize=6.3)
    wb(ax, 0.4, 6.5, 4.4, 1.2, "Name", fs=7, fc="white")
    wb(ax, 5.2, 6.5, 4.4, 1.2, "Phone", fs=7, fc="white")
    wb(ax, 0.4, 4.8, 9.2, 1.2, "Email", fs=7, fc="white")
    wb(ax, 0.4, 2.6, 9.2, 1.8, "Special requests", fs=7, fc="white")
    wb(ax, 0.4, 1.0, 3.4, 1.1, "Request booking", fs=6.5, fc="#cfcfcf")
    ax = axes[3]; frame(ax, "Contact")
    ax.text(0.4, 12.4, "Contact us", fontsize=9, fontweight="bold")
    wb(ax, 0.4, 1.4, 5.6, 10.4, "", fc="white")
    ax.text(0.6, 11.3, "Send us a message", fontsize=7, fontweight="bold")
    for i, lab in enumerate(["Your name", "Email", "Phone (optional)", "Subject"]):
        wb(ax, 0.6, 9.6 - i * 1.6, 5.2, 1.1, lab, fs=6.5, fc="white")
    wb(ax, 0.6, 2.8, 5.2, 1.9, "Message", fs=6.5, fc="white")
    wb(ax, 0.6, 1.6, 2.4, 0.9, "Send message", fs=6, fc="#cfcfcf")
    wb(ax, 6.3, 7.2, 3.3, 4.6, "Find us\nname, address\nphone, hours", fs=6.5, fc="#ececec")
    fig.tight_layout(h_pad=2.5, w_pad=1.5)
    fig.savefig(f"{OUT}/wireframes.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


sitemap(); usecase_diagram(); architecture(); class_diagram(); wireframes()
print("done", sorted(os.listdir(OUT)))
