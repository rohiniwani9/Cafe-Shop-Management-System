from tkinter import *
from tkinter import messagebox
import tkinter.font as tkfont
from PIL import Image, ImageTk, ImageDraw, ImageFont
import pymysql
import os
import time
import math
import random

# Other imports for your classes
from product import productClass
from Customer import customerClass
from Suppliers import supplierClass
from billing import billClass
from sales import SaleClass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------- COLOR THEME ----------
C_HEADER = "#2b1d16"     # dark espresso
C_SIDEBAR = "#3e2723"    # coffee brown
C_SIDEBAR_HOVER = "#5d4037"
C_ACCENT = "#c8a27a"     # latte
C_BG = "#f5efe6"         # cream
C_CLOCK = "#1b110c"

LANCZOS = getattr(Image, "Resampling", Image).LANCZOS


# ======================================================
#   ARTWORK DRAWN WITH PILLOW (no image files needed)
# ======================================================
def get_font(size, bold=False):
    size = max(8, int(size))
    names = (["georgiab.ttf", "arialbd.ttf", "DejaVuSerif-Bold.ttf"] if bold
             else ["georgia.ttf", "arial.ttf", "DejaVuSerif.ttf"])
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    try:
        return ImageFont.load_default(size)
    except Exception:
        return ImageFont.load_default()


def make_cup(size):
    """Draw a coffee cup with steam and green grapes. Returns RGBA image."""
    size = max(16, int(size))
    S = size * 4
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # saucer
    d.ellipse([0.10 * S, 0.78 * S, 0.90 * S, 0.92 * S], fill=(224, 208, 190, 255))
    d.ellipse([0.16 * S, 0.80 * S, 0.84 * S, 0.89 * S], fill=(245, 236, 224, 255))

    # handle
    d.arc([0.58 * S, 0.45 * S, 0.86 * S, 0.72 * S], -90, 90,
          fill=(255, 255, 255, 255), width=int(0.055 * S))

    # cup body
    d.rounded_rectangle([0.20 * S, 0.38 * S, 0.72 * S, 0.82 * S],
                        radius=int(0.13 * S), fill=(255, 255, 255, 255))
    d.rectangle([0.20 * S, 0.38 * S, 0.72 * S, 0.55 * S], fill=(255, 255, 255, 255))

    # coffee surface
    d.ellipse([0.20 * S, 0.33 * S, 0.72 * S, 0.45 * S], fill=(255, 255, 255, 255))
    d.ellipse([0.23 * S, 0.35 * S, 0.69 * S, 0.435 * S], fill=(101, 67, 33, 255))

    # grape cluster on the cup
    gr = 0.045 * S
    gx, gy = 0.46 * S, 0.52 * S
    pts = [(-1.5, 0), (-0.5, 0), (0.5, 0), (1.5, 0),
           (-1, 1.7), (0, 1.7), (1, 1.7), (-0.5, 3.4), (0.5, 3.4), (0, 5.0)]
    for i, (px, py) in enumerate(pts):
        cx, cy = gx + px * gr * 1.9, gy + py * gr * 1.15
        col = (76, 175, 80, 255) if i % 2 == 0 else (102, 187, 106, 255)
        d.ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=col)
        d.ellipse([cx - gr * 0.5, cy - gr * 0.6, cx - gr * 0.1, cy - gr * 0.2],
                  fill=(200, 230, 201, 255))
    d.line([gx, gy - gr, gx + gr * 2, gy - gr * 3.2], fill=(93, 64, 55, 255), width=int(0.015 * S))
    d.ellipse([gx + gr * 1.2, gy - gr * 4.2, gx + gr * 3.6, gy - gr * 2.6], fill=(56, 142, 60, 255))

    # steam
    for k, x0 in enumerate([0.32 * S, 0.46 * S, 0.60 * S]):
        pts_s = []
        for t in range(0, 41):
            y = 0.30 * S - t * 0.0050 * S - k * 0.01 * S
            x = x0 + 0.025 * S * math.sin(t / 40 * math.pi * 3 + k)
            pts_s.append((x, y))
        d.line(pts_s, fill=(255, 255, 255, 190), width=int(0.028 * S), joint="curve")

    return img.resize((size, size), LANCZOS)


def make_bean(w=46, h=30):
    w, h = max(8, int(w)), max(6, int(h))
    S = 4
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, w * S - 1, h * S - 1], fill=(92, 58, 38, 255))
    d.ellipse([4 * S, 3 * S, w * S - 4 * S, h * S - 3 * S], fill=(110, 72, 48, 255))
    d.arc([w * S * 0.15, -h * S * 0.2, w * S * 0.85, h * S * 1.2], 200, 340,
          fill=(55, 33, 22, 255), width=3 * S)
    return img.resize((w, h), LANCZOS)


def make_banner(W, H):
    """Big welcome banner with gradient, beans, text and cup (scales to any size)."""
    W, H = max(200, int(W)), max(120, int(H))
    s = min(W / 1130, H / 400)          # scale factor relative to the original design

    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top, bottom = (43, 29, 22), (121, 85, 72)
    for y in range(H):
        t = y / max(H - 1, 1)
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=col)

    # scattered coffee beans
    rnd = random.Random(7)
    img = img.convert("RGBA")
    count = min(90, int(26 * (W * H) / (1130 * 400)))
    for _ in range(count):
        bean = make_bean(rnd.randint(34, 58) * s, rnd.randint(22, 38) * s)
        bean = bean.rotate(rnd.randint(0, 359), expand=True, resample=Image.BICUBIC)
        a = bean.split()[3].point(lambda v: int(v * 0.35))
        bean.putalpha(a)
        bx = rnd.randint(0, max(1, W - bean.width))
        by = rnd.randint(0, max(1, H - bean.height))
        img.alpha_composite(bean, (bx, by))

    d = ImageDraw.Draw(img)

    # cup on the right
    cup = make_cup(min(int(H * 0.95), int(W * 0.45)))
    img.alpha_composite(cup, (W - cup.width - int(40 * s), max(0, int((H - cup.height) / 2))))

    # text on the left
    left = int(50 * s)
    ty = int(H * 0.16)
    d.text((left, ty), "Green Grape Cafe", font=get_font(58 * s, True), fill=(255, 255, 255))
    d.rectangle([left + 2, ty + int(82 * s), left + 2 + int(200 * s), ty + int(86 * s)],
                fill=(200, 162, 122))
    d.text((left + 2, ty + int(105 * s)), "Fresh Coffee  \u2022  Fresh Moments",
           font=get_font(28 * s), fill=(240, 220, 195))
    d.text((left + 2, ty + int(175 * s)),
           "Manage billing, products, customers,\nsuppliers and sales from the menu.",
           font=get_font(20 * s), fill=(215, 195, 175), spacing=int(8 * s))

    return img.convert("RGB")


# ======================================================
#                    MAIN DASHBOARD
# ======================================================
class IMS:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1350x700+0+0")
        self.root.minsize(900, 560)
        self.root.title("Cafe Management System")
        self.root.config(bg=C_BG)

        # -------- ensure bill folder exists --------
        if not os.path.exists("bill"):
            os.mkdir("bill")

        self.scale = 1.0
        self._job = None
        self._banner_size = None
        self._logo_sizes = (0, 0)
        self.cards = []
        self.menu_buttons = []

        # ---------- SCALABLE FONTS ----------
        self.base_sizes = {
            "title": 34, "clock": 16, "menu_head": 20, "menu_btn": 18,
            "card_icon": 36, "card_val": 38, "card_title": 15,
        }
        self.fonts = {
            "title": tkfont.Font(family="times new roman", size=34, weight="bold"),
            "clock": tkfont.Font(family="times new roman", size=16),
            "menu_head": tkfont.Font(family="times new roman", size=20, weight="bold"),
            "menu_btn": tkfont.Font(family="times new roman", size=18, weight="bold"),
            "card_icon": tkfont.Font(family="Segoe UI Emoji", size=36),
            "card_val": tkfont.Font(family="goudy old style", size=38, weight="bold"),
            "card_title": tkfont.Font(family="goudy old style", size=15),
        }

        # ---------- TITLE BAR ----------
        self.icon_title = ImageTk.PhotoImage(make_cup(58))
        self.title = Label(self.root, text="  Green Grape Cafe Management System",
                           image=self.icon_title, compound=LEFT,
                           font=self.fonts["title"],
                           bg=C_HEADER, fg="white", anchor="w", padx=20)

        # ---------- CLOCK BAR ----------
        self.lbl_clock = Label(self.root,
                               text="Date: DD-MM-YYYY\t\t Time: HH:MM:SS",
                               font=self.fonts["clock"], bg=C_ACCENT, fg=C_CLOCK)

        # ---------- LEFT MENU ----------
        self.LeftMenu = Frame(self.root, bg=C_SIDEBAR, bd=0)

        self.MenuLogo = ImageTk.PhotoImage(make_cup(130))
        self.lbl_menu_logo = Label(self.LeftMenu, image=self.MenuLogo, bg=C_SIDEBAR)
        self.lbl_menu_logo.pack(side=TOP, pady=(15, 5))

        Label(self.LeftMenu, text="MENU", font=self.fonts["menu_head"],
              bg=C_SIDEBAR, fg=C_ACCENT).pack(side=TOP, fill=X, pady=(0, 10))

        menu_items = [
            ("\U0001F465  Customers", self.customer, C_SIDEBAR),
            ("\U0001F69A  Suppliers", self.suppliers, C_SIDEBAR),
            ("\u2615  Products", self.product, C_SIDEBAR),
            ("\U0001F9FE  Billing", self.bill, C_SIDEBAR),
            ("\U0001F4C8  Sales", self.sale, C_SIDEBAR),
            ("\u23FB  Exit", self.exit_application, "#7f1d1d"),
        ]
        for text, cmd, color in menu_items:
            self.make_menu_button(self.LeftMenu, text, cmd, color)

        # ---------- DASHBOARD CARDS ----------
        self.lbl_customers = self.make_card("Total Customers", "\U0001F465", "#00897b")
        self.lbl_suppliers = self.make_card("Total Suppliers", "\U0001F69A", "#e65100")
        self.lbl_products = self.make_card("Total Products", "\u2615", "#5d4037")
        self.lbl_sales = self.make_card("Total Sales", "\U0001F4B0", "#7b1fa2")

        # ---------- BANNER ----------
        self.banner_label = Label(self.root, bd=0, bg=C_BG)
        self.banner_photo = None

        # ---------- RESIZE HANDLING ----------
        self.root.bind("<Configure>", self.on_resize)

        # Opens maximized. Delete these 4 lines if you don't want that.
        try:
            self.root.state("zoomed")
        except Exception:
            pass

        self.root.after(100, self.relayout)

        # ---------- START UPDATES ----------
        self.update_clock()
        self.update_stats()

    # ---------- UI HELPERS ----------
    def make_menu_button(self, parent, text, command, color):
        btn = Button(parent, text=text, command=command,
                     font=self.fonts["menu_btn"],
                     bg=color, fg="white", activebackground=C_SIDEBAR_HOVER,
                     activeforeground="white", bd=0, anchor="w", padx=20,
                     pady=0, cursor="hand2")
        btn.pack(fill=X, pady=1, ipady=8)
        hover = C_SIDEBAR_HOVER if color == C_SIDEBAR else "#b91c1c"
        btn.bind("<Enter>", lambda e: btn.config(bg=hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))
        self.menu_buttons.append(btn)
        return btn

    def make_card(self, title, icon, color):
        card = Frame(self.root, bg=color, bd=0)

        Label(card, text=icon, font=self.fonts["card_icon"],
              bg=color, fg="white").place(relx=0.04, rely=0.18)

        value = Label(card, text="0", font=self.fonts["card_val"],
                      bg=color, fg="white", anchor="e")
        value.place(relx=0.32, rely=0.04, relwidth=0.64, relheight=0.52)

        Label(card, text=title, font=self.fonts["card_title"],
              bg=color, fg="#f1f1f1", anchor="e").place(relx=0.18, rely=0.60,
                                                         relwidth=0.78, relheight=0.24)

        Frame(card, bg="white").place(relx=0, rely=0.95, relwidth=1, relheight=0.05)

        self.cards.append(card)
        return value

    # ---------- RESPONSIVE LAYOUT ----------
    def on_resize(self, event):
        if event.widget is not self.root:
            return
        if self._job:
            self.root.after_cancel(self._job)
        self._job = self.root.after(80, self.relayout)

    def relayout(self):
        self._job = None
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        if w < 300 or h < 300:
            return

        s = max(0.7, min(w / 1350, h / 700, 2.2))

        # fonts
        if abs(s - self.scale) > 0.01:
            self.scale = s
            for key, font in self.fonts.items():
                font.configure(size=max(8, int(self.base_sizes[key] * s)))
            for btn in self.menu_buttons:
                btn.pack_configure(ipady=int(8 * s))

        # logos
        title_logo, side_logo = int(58 * s), int(130 * s)
        if (title_logo, side_logo) != self._logo_sizes:
            self._logo_sizes = (title_logo, side_logo)
            self.icon_title = ImageTk.PhotoImage(make_cup(title_logo))
            self.title.config(image=self.icon_title)
            self.MenuLogo = ImageTk.PhotoImage(make_cup(side_logo))
            self.lbl_menu_logo.config(image=self.MenuLogo)

        # bars + sidebar
        th, ch, sw = int(70 * s), int(32 * s), int(210 * s)
        self.title.place(x=0, y=0, width=w, height=th)
        self.lbl_clock.place(x=0, y=th, width=w, height=ch)
        self.LeftMenu.place(x=0, y=th + ch, width=sw, height=h - th - ch)

        # content area
        pad = int(20 * s)
        gap = int(30 * s)
        x0 = sw + pad
        cw = w - sw - 2 * pad
        y0 = th + ch + pad
        card_w = int((cw - 3 * gap) / 4)
        card_h = int(130 * s)

        for i, card in enumerate(self.cards):
            card.place(x=x0 + i * (card_w + gap), y=y0, width=card_w, height=card_h)

        # banner
        by = y0 + card_h + pad
        bw, bh = cw, h - by - pad
        if bw > 100 and bh > 80:
            self.banner_label.place(x=x0, y=by, width=bw, height=bh)
            if (bw, bh) != self._banner_size:
                self._banner_size = (bw, bh)
                self.set_banner(bw, bh)

    def set_banner(self, bw, bh):
        banner_file = os.path.join(BASE_DIR, "cafe_banner.png")  # optional: your own image
        try:
            if os.path.exists(banner_file):
                img = Image.open(banner_file).convert("RGB").resize((bw, bh), LANCZOS)
            else:
                img = make_banner(bw, bh)
        except Exception as e:
            print(f"[BANNER ERROR] {e}")
            img = make_banner(bw, bh)
        self.banner_photo = ImageTk.PhotoImage(img)
        self.banner_label.config(image=self.banner_photo)

    # ---------- MENU FUNCTIONS ----------
    def product(self):
        new_win = Toplevel(self.root)
        productClass(new_win)

    def customer(self):
        new_win = Toplevel(self.root)
        customerClass(new_win)

    def sale(self):
        new_win = Toplevel(self.root)
        obj = SaleClass(new_win)
        obj.show_sales()

    def suppliers(self):
        new_win = Toplevel(self.root)
        supplierClass(new_win)

    def bill(self):
        new_win = Toplevel(self.root)
        billClass(new_win)

    # ---------- CLOCK (every second) ----------
    def update_clock(self):
        date_ = time.strftime("%d-%m-%Y")
        time_ = time.strftime("%I:%M:%S %p")
        self.lbl_clock.config(
            text=f"Welcome to Green Grape Cafe \t\t Date: {date_}\t\t Time: {time_}")
        self.lbl_clock.after(1000, self.update_clock)

    # ---------- DASHBOARD NUMBERS (every 5 seconds) ----------
    def update_stats(self):
        con = None
        try:
            con = pymysql.connect(host="localhost", user="root",
                                  password="123456", database="cafe_system")
            cur = con.cursor()

            cur.execute("SELECT COUNT(*) FROM products")
            self.lbl_products.config(text=str(cur.fetchone()[0]))

            cur.execute("SELECT COUNT(*) FROM customer")
            self.lbl_customers.config(text=str(cur.fetchone()[0]))

            cur.execute("SELECT COUNT(*) FROM supplier")
            self.lbl_suppliers.config(text=str(cur.fetchone()[0]))

            self.lbl_sales.config(text=str(len(os.listdir("bill"))))

        except Exception as ex:
            # print instead of popup so it doesn't repeat every few seconds
            print(f"[DASHBOARD UPDATE ERROR] {ex}")
        finally:
            if con is not None:
                con.close()

        self.root.after(5000, self.update_stats)

    # ---------- EXIT ----------
    def exit_application(self):
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            self.root.destroy()


# ---------- RUN APP ----------
if __name__ == "__main__":
    root = Tk()
    IMS(root)
    root.mainloop()
