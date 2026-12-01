"""Build the screenshot composites used as Figures 5 to 7 (run in the folder that holds shots/)."""
import os
import shutil

from PIL import Image, ImageDraw

FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")


def grid(files, cols, cell=(1280, 800), gap=24, out="x.png", scale=0.5):
    rows = (len(files) + cols - 1) // cols
    W = cols * cell[0] + (cols + 1) * gap
    H = rows * cell[1] + (rows + 1) * gap
    img = Image.new("RGB", (W, H), "#ffffff")
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB")
        im = im.crop((0, 0, cell[0], min(cell[1], im.size[1])))
        x = gap + (i % cols) * (cell[0] + gap)
        y = gap + (i // cols) * (cell[1] + gap)
        img.paste(im, (x, y))
        ImageDraw.Draw(img).rectangle([x - 1, y - 1, x + im.size[0], y + im.size[1]], outline="#888888", width=2)
    img = img.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
    img.save(out)
    print(out, img.size)


grid(["shots/home.png", "shots/menu_category.png", "shots/contact.png", "shots/reserve.png"], 2,
     out=os.path.join(FIG, "fig5_desktop.png"))
grid(["shots/mobile_home.png", "shots/mobile_nav_open.png", "shots/mobile_category.png", "shots/mobile_contact.png"], 4,
     cell=(375, 812), out=os.path.join(FIG, "fig6_mobile.png"), scale=0.8)
grid(["shots/admin_dashboard.png", "shots/admin_messages.png", "shots/admin_menu.png", "shots/admin_reports.png"], 2,
     out=os.path.join(FIG, "fig7_backoffice.png"))
for src, dst in [("diagrams/sitemap.png", "fig1_sitemap.png"), ("diagrams/wireframes.png", "fig2_wireframes.png"),
                 ("diagrams/usecase.png", "fig3_usecase.png"), ("diagrams/architecture.png", "fig4_architecture.png"),
                 ("diagrams/class_diagram.png", "fig8_class.png")]:
    shutil.copy(src, os.path.join(FIG, dst))
print("figures copied")
