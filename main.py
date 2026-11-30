import os
import sqlite3
import arabic_reshaper
from bidi.algorithm import get_display
from kivy.app import App
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.textinput import TextInput

FONT = "Amiri-Regular.ttf"
LabelBase.register(name="Arabic", fn_regular=FONT)

BG = (0.07, 0.07, 0.07, 1)
CARD = (0.15, 0.15, 0.15, 1)
HEADER = (0.1, 0.22, 0.32, 1)
BLUE = (0.2, 0.45, 0.8, 1)
GREY = (0.65, 0.65, 0.65, 1)
WHITE = (1, 1, 1, 1)

Window.clearcolor = BG

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    buy_price REAL NOT NULL,
    sell_price REAL NOT NULL,
    quantity INTEGER NOT NULL
)
"""


def ar(text):
    return get_display(arabic_reshaper.reshape(str(text)))


def label(text, size=16, color=WHITE, halign="center"):
    lb = Label(text=ar(text), font_name="Arabic", font_size=f"{size}sp",
               color=color, halign=halign, valign="middle",
               size_hint_y=None, height=size * 2.2)
    lb.bind(size=lambda s, v: setattr(s, "text_size", (v[0], None)))
    return lb


def button(text, cb):
    return Button(text=ar(text), font_name="Arabic", background_color=BLUE,
                  on_press=cb)


class Panel(BoxLayout):
    def __init__(self, color=CARD, radius=16, **kw):
        super().__init__(**kw)
        with self.canvas.before:
            Color(*color)
            self._bg = RoundedRectangle(radius=[radius])
        self.bind(pos=self._sync, size=self._sync)

    def _sync(self, *args):
        self._bg.pos = self.pos
        self._bg.size = self.size


class Card(Panel):
    def __init__(self, title, subtitle, cb, **kw):
        super().__init__(orientation="vertical", padding=12, spacing=4, **kw)
        self.cb = cb
        self.add_widget(label(title, 22))
        self.add_widget(label(subtitle, 14, GREY))

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.cb()
            return True
        return super().on_touch_down(touch)


class HomeScreen(Screen):
    def __init__(self, app, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=16, spacing=12)

        header = Panel(color=HEADER, radius=20, orientation="vertical",
                       padding=16, size_hint_y=None, height=170)
        header.add_widget(label("برنامج حسابات المحلات", 24))
        header.add_widget(label("نظام إدارة المنتجات والمبيعات والمخزون", 14, GREY))
        root.add_widget(header)

        grid = GridLayout(cols=2, spacing=12, size_hint_y=None, height=412)
        grid.add_widget(Card("المبيعات", "تسجيل الفواتير",
                             lambda: app.show("soon", "المبيعات")))
        grid.add_widget(Card("المنتجات", "إضافة وتعديل وحذف",
                             lambda: app.show("products")))
        grid.add_widget(Card("التقارير", "الأرباح والخسائر",
                             lambda: app.show("soon", "التقارير")))
        grid.add_widget(Card("المخزون", "متابعة الكميات",
                             lambda: app.show("soon", "المخزون")))
        root.add_widget(grid)

        customers = Card("قاعدة بيانات العميل", "بيانات العملاء والتعاملات",
                         lambda: app.show("soon", "قاعدة بيانات العميل"),
                         size_hint_y=None, height=120)
        root.add_widget(customers)
        self.add_widget(root)


class ProductsScreen(Screen):
    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.app = app
        root = BoxLayout(orientation="vertical", padding=12, spacing=8)

        top = BoxLayout(size_hint_y=None, height=56, spacing=8)
        top.add_widget(button("رجوع", lambda *a: app.show("home")))
        top.add_widget(label("المنتجات", 22))
        root.add_widget(top)

        form = GridLayout(cols=2, size_hint_y=None, height=230, spacing=6)
        self.inputs = {}
        fields = [
            ("name", "اسم المنتج", None),
            ("buy", "سعر الشراء", "float"),
            ("sell", "سعر البيع", "float"),
            ("qty", "الكمية", "int"),
        ]
        for key, text, flt in fields:
            form.add_widget(label(text, 16, halign="right"))
            ti = TextInput(multiline=False, input_filter=flt,
                           font_name="Arabic", halign="right")
            self.inputs[key] = ti
            form.add_widget(ti)
        root.add_widget(form)

        btns = BoxLayout(size_hint_y=None, height=50, spacing=8)
        btns.add_widget(button("إضافة منتج", self.add_product))
        btns.add_widget(button("عرض المنتجات", self.show_products))
        root.add_widget(btns)

        self.output = Label(text="", font_name="Arabic", halign="right",
                            valign="top", size_hint_y=None)
        self.output.bind(width=lambda s, w: setattr(s, "text_size", (w, None)),
                         texture_size=lambda s, t: setattr(s, "height", t[1]))
        scroll = ScrollView()
        scroll.add_widget(self.output)
        root.add_widget(scroll)
        self.add_widget(root)

    def add_product(self, *args):
        try:
            name = self.inputs["name"].text.strip()
            if not name:
                raise ValueError
            buy = float(self.inputs["buy"].text)
            sell = float(self.inputs["sell"].text)
            qty = int(self.inputs["qty"].text)
            self.app.db.execute(
                "INSERT INTO products (name, buy_price, sell_price, quantity) "
                "VALUES (?, ?, ?, ?)", (name, buy, sell, qty))
            self.app.db.commit()
            self.output.text = ar("تمت إضافة المنتج بنجاح")
            for ti in self.inputs.values():
                ti.text = ""
        except ValueError:
            self.output.text = ar("من فضلك اكتب البيانات بشكل صحيح")

    def show_products(self, *args):
        rows = self.app.db.execute("SELECT * FROM products").fetchall()
        if not rows:
            self.output.text = ar("لا توجد منتجات")
            return
        lines = [
            ar(f"[{p[0]}] {p[1]} | شراء: {p[2]} | بيع: {p[3]} | كمية: {p[4]}")
            for p in rows
        ]
        self.output.text = "\n".join(lines)


class SoonScreen(Screen):
    def __init__(self, app, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=12, spacing=8)
        top = BoxLayout(size_hint_y=None, height=56, spacing=8)
        top.add_widget(button("رجوع", lambda *a: app.show("home")))
        root.add_widget(top)
        self.msg = label("", 20)
        root.add_widget(self.msg)
        self.add_widget(root)


class ShopApp(App):
    def build(self):
        path = os.path.join(self.user_data_dir, "shop_001.db")
        self.db = sqlite3.connect(path)
        self.db.execute(CREATE_SQL)
        self.db.commit()

        self.sm = ScreenManager()
        self.sm.add_widget(HomeScreen(self, name="home"))
        self.sm.add_widget(ProductsScreen(self, name="products"))
        self.sm.add_widget(SoonScreen(self, name="soon"))
        return self.sm

    def show(self, name, title=None):
        if name == "soon":
            self.sm.get_screen("soon").msg.text = ar(f"{title} - قريباً")
        self.sm.current = name

    def on_stop(self):
        self.db.close()


if __name__ == "__main__":
    ShopApp().run()
