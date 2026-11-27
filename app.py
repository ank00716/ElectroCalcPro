"""ElectroCalc Pro - Electronic Engineering Toolkit  (frontend / GUI).

Run:  python app.py
"""
import customtkinter as ctk
import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

import engine
from engine import CATEGORIES, CAT_ICON, REGISTRY
from storage import Storage

# ------------------------------------------------------------------ theme (light, dark)
BG = ("#EAF0FA", "#0A0F1E")
SIDE = ("#D9E4F5", "#060A14")
CARD = ("#FFFFFF", "#111A33")
CARD2 = ("#EEF3FC", "#0D1428")
BORDER = ("#C5D3EA", "#1E2D52")
TEXT = ("#0B1B33", "#E6F1FF")
MUTED = ("#5B6B85", "#8EA0C0")
CYAN = ("#0089A3", "#00E5FF")
BLUE = ("#2962FF", "#2979FF")
HILITE = ("#D6F4FA", "#0B2A45")
ONACCENT = ("#FFFFFF", "#001018")
DANGER = ("#C62828", "#FF5252")


def F(size=13, weight="normal", mono=False):
    return ctk.CTkFont(family="Consolas" if mono else "Segoe UI", size=size, weight=weight)


def bind_click(widget, cb):
    if isinstance(widget, ctk.CTkButton):
        return
    widget.bind("<Button-1>", lambda e: cb(), add="+")
    try:
        widget.configure(cursor="hand2")
    except Exception:
        pass
    for ch in widget.winfo_children():
        bind_click(ch, cb)


def hover_card(card):
    def enter(_):
        card.configure(border_color=CYAN)

    def leave(_):
        x, y = card.winfo_pointerxy()
        w = card.winfo_containing(x, y)
        if w is not None and str(w).startswith(str(card)):
            return
        card.configure(border_color=BORDER)
    card.bind("<Enter>", enter)
    card.bind("<Leave>", leave)


# ------------------------------------------------------------------ reusable widgets
class CardGrid(ctk.CTkFrame):
    """Responsive grid: the number of columns follows the available width."""

    def __init__(self, master, min_w=260):
        super().__init__(master, fg_color="transparent")
        self.min_w, self.cols, self.cards = min_w, 0, []
        self.bind("<Configure>", self._relayout)

    def set_cards(self, builders):
        for c in self.cards:
            c.destroy()
        self.cards = [b(self) for b in builders]
        self.cols = 0
        self._relayout()

    def _relayout(self, event=None):
        cols = max(1, self.winfo_width() // self.min_w)
        if cols == self.cols:
            return
        self.cols = cols
        for c in range(12):
            self.grid_columnconfigure(c, weight=1 if c < cols else 0, uniform="g" if c < cols else "")
        for i, card in enumerate(self.cards):
            card.grid(row=i // cols, column=i % cols, padx=6, pady=6, sticky="nsew")


def calc_card(parent, app, c):
    card = ctk.CTkFrame(parent, corner_radius=16, fg_color=CARD, border_width=1, border_color=BORDER)
    top = ctk.CTkFrame(card, fg_color="transparent")
    top.pack(fill="x", padx=14, pady=(12, 0))
    ctk.CTkLabel(top, text=c.icon, width=46, height=46, corner_radius=12, fg_color=HILITE,
                 text_color=CYAN, font=F(20, "bold")).pack(side="left")
    star = ctk.CTkButton(top, text="★" if app.storage.is_fav(c.key) else "☆", width=32, height=32, fg_color="transparent",
                         hover_color=HILITE, text_color=CYAN, font=F(18))
    star.configure(command=lambda: star.configure(text="★" if app.storage.toggle_fav(c.key) else "☆"))
    star.pack(side="right")
    ctk.CTkLabel(card, text=c.name, font=F(15, "bold"), text_color=TEXT, anchor="w", justify="left",
                 wraplength=210).pack(fill="x", padx=14, pady=(8, 0))
    ctk.CTkLabel(card, text=c.desc, font=F(12), text_color=MUTED, anchor="w", justify="left",
                 wraplength=210).pack(fill="x", padx=14, pady=(2, 4))
    ctk.CTkLabel(card, text=c.category, font=F(11), text_color=CYAN, anchor="w").pack(fill="x", padx=14, pady=(0, 12))
    bind_click(card, lambda: app.show("calc:" + c.key))
    hover_card(card)
    return card


def category_card(parent, app, name, icon, desc):
    n = len(engine.in_category(name))
    card = ctk.CTkFrame(parent, corner_radius=16, fg_color=CARD, border_width=1, border_color=BORDER)
    ctk.CTkLabel(card, text=icon, width=50, height=50, corner_radius=14, fg_color=BLUE, text_color="white",
                 font=F(22)).pack(anchor="w", padx=14, pady=(14, 0))
    ctk.CTkLabel(card, text=name, font=F(15, "bold"), text_color=TEXT, anchor="w").pack(fill="x", padx=14, pady=(8, 0))
    ctk.CTkLabel(card, text=desc, font=F(12), text_color=MUTED, anchor="w", justify="left",
                 wraplength=210).pack(fill="x", padx=14)
    ctk.CTkLabel(card, text=f"{n} tool{'s' if n != 1 else ''}", font=F(12, "bold"), text_color=CYAN,
                 anchor="w").pack(fill="x", padx=14, pady=(4, 14))
    bind_click(card, lambda: app.show("cat:" + name))
    hover_card(card)
    return card


def section_title(parent, text, sub=None):
    box = ctk.CTkFrame(parent, fg_color="transparent")
    box.pack(fill="x", pady=(18, 4))
    ctk.CTkLabel(box, text=text, font=F(18, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
    if sub:
        ctk.CTkLabel(box, text=sub, font=F(12), text_color=MUTED, anchor="w").pack(fill="x")


def stat_card(parent, icon, value, label):
    card = ctk.CTkFrame(parent, corner_radius=16, fg_color=CARD, border_width=1, border_color=BORDER)
    ctk.CTkLabel(card, text=icon, font=F(24), text_color=CYAN).pack(side="left", padx=(16, 8), pady=14)
    box = ctk.CTkFrame(card, fg_color="transparent")
    box.pack(side="left", pady=10, padx=(0, 18))
    ctk.CTkLabel(box, text=str(value), font=F(24, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
    ctk.CTkLabel(box, text=label, font=F(12), text_color=MUTED, anchor="w").pack(fill="x")
    return card


def draw_plot(holder, plot):
    for w in holder.winfo_children():
        w.destroy()
    dark = ctk.get_appearance_mode() == "Dark"
    bg, fg, grid = ("#111A33", "#E6F1FF", "#2A3B66") if dark else ("#FFFFFF", "#0B1B33", "#D5DEEE")
    cols = ["#00E5FF", "#FFB300", "#FF4081", "#69F0AE", "#B388FF", "#2979FF"] if dark else \
           ["#0089A3", "#E65100", "#C2185B", "#2E7D32", "#6A1B9A", "#2962FF"]
    fig = Figure(figsize=(7, 3.8), dpi=100, facecolor=bg)
    ax = fig.add_subplot(111, facecolor=bg)
    for i, s in enumerate(plot["series"]):
        kw = dict(color=cols[i % len(cols)], label=s["label"])
        if s["kind"] == "point":
            ax.plot(s["x"], s["y"], "o", markersize=9, **kw)
        elif s["kind"] == "step":
            ax.step(s["x"], s["y"], where="post", linewidth=2.2, **kw)
        else:
            ax.plot(s["x"], s["y"], linewidth=2.2, **kw)
    if plot.get("logx"):
        ax.set_xscale("log")
    if plot.get("logy"):
        ax.set_yscale("log")
    ax.set_title(plot.get("title", ""), color=fg, fontsize=12, fontweight="bold")
    ax.set_xlabel(plot.get("xlabel", ""), color=fg)
    ax.set_ylabel(plot.get("ylabel", ""), color=fg)
    ax.tick_params(colors=fg)
    for sp in ax.spines.values():
        sp.set_color(grid)
    ax.grid(True, color=grid, alpha=0.7, which="both" if plot.get("logx") else "major")
    if len(plot["series"]) > 1 or plot["series"][0]["label"]:
        ax.legend(facecolor=bg, edgecolor=grid, labelcolor=fg, fontsize=9)
    fig.tight_layout()
    canvas = FigureCanvasTkAgg(fig, master=holder)
    tb = NavigationToolbar2Tk(canvas, holder, pack_toolbar=False)
    try:
        tb.config(background=bg)
        for ch in tb.winfo_children():
            try:
                ch.config(background=bg)
            except Exception:
                pass
        tb._message_label.config(foreground=fg)
    except Exception:
        pass
    tb.update()
    tb.pack(side="bottom", fill="x")
    canvas.get_tk_widget().pack(fill="both", expand=True)
    canvas.draw()


# ------------------------------------------------------------------------- pages
class Page(ctk.CTkScrollableFrame):
    def __init__(self, app):
        super().__init__(app.content, fg_color="transparent", scrollbar_button_color=BORDER)
        self.app = app

    def refresh(self):
        pass

    def heading(self, text, sub=None):
        ctk.CTkLabel(self, text=text, font=F(28, "bold"), text_color=TEXT, anchor="w").pack(fill="x", pady=(4, 0))
        if sub:
            ctk.CTkLabel(self, text=sub, font=F(13), text_color=MUTED, anchor="w").pack(fill="x", pady=(0, 6))

    def clear(self):
        for w in self.winfo_children():
            w.destroy()


class DashboardPage(Page):
    def refresh(self):
        self.clear()
        app, st = self.app, self.app.storage
        hero = ctk.CTkFrame(self, corner_radius=22, fg_color=("#DCEBFF", "#0F2347"), border_width=1, border_color=CYAN)
        hero.pack(fill="x", pady=(4, 8))
        ctk.CTkLabel(hero, text="⚡", width=70, height=70, corner_radius=20, fg_color=BLUE, text_color="white",
                     font=F(34)).pack(side="left", padx=22, pady=20)
        box = ctk.CTkFrame(hero, fg_color="transparent")
        box.pack(side="left", pady=16)
        ctk.CTkLabel(box, text="Welcome to ElectroCalc Pro", font=F(28, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(box, text="Your electronic engineering toolkit – calculators, waveforms and digital tools in one place.",
                     font=F(13), text_color=MUTED, anchor="w", wraplength=640, justify="left").pack(fill="x")

        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", pady=4)
        for i, (ic, val, lab) in enumerate([("🧮", len(REGISTRY), "Available calculators"), ("🗂", len(CATEGORIES), "Categories"),
                                            ("★", len(st.settings["favourites"]), "Favourite tools"), ("🕘", st.history_count(), "Saved calculations")]):
            stats.grid_columnconfigure(i, weight=1, uniform="s")
            stat_card(stats, ic, val, lab).grid(row=0, column=i, padx=6, sticky="ew")

        section_title(self, "🕘 Recently used")
        rec = [engine.get(k) for k in st.settings["recent"] if any(c.key == k for c in REGISTRY)][:4]
        self._cards(rec, "Calculators you open will show up here.")
        section_title(self, "★ Favourite tools", "Tap the ☆ on any calculator card to pin it here.")
        favs = [engine.get(k) for k in st.settings["favourites"] if any(c.key == k for c in REGISTRY)]
        self._cards(favs, "No favourites yet.")
        section_title(self, "🚀 Quick access")
        g = CardGrid(self)
        g.pack(fill="x")
        g.set_cards([lambda p, n=n, i=i, d=d: category_card(p, app, n, i, d) for n, i, d in CATEGORIES])
        section_title(self, "🧾 Calculation history", "Your latest saved calculations")
        hist = st.history(5)
        if not hist:
            ctk.CTkLabel(self, text="Nothing calculated yet.", text_color=MUTED, anchor="w").pack(fill="x", padx=6)
        for h in hist:
            HistoryPage.row(self, app, h)

    def _cards(self, calcs, empty):
        if not calcs:
            ctk.CTkLabel(self, text=empty, text_color=MUTED, anchor="w", font=F(13)).pack(fill="x", padx=6)
            return
        g = CardGrid(self)
        g.pack(fill="x")
        g.set_cards([lambda p, c=c: calc_card(p, self.app, c) for c in calcs])


class CategoryPage(Page):
    def __init__(self, app, cat):
        super().__init__(app)
        desc = next(d for n, i, d in CATEGORIES if n == cat)
        self.heading(f"{CAT_ICON[cat]}  {cat}", desc)
        self.grid_ = CardGrid(self)
        self.cat = cat
        self.grid_.pack(fill="x")

    def refresh(self):
        self.grid_.set_cards([lambda p, c=c: calc_card(p, self.app, c) for c in engine.in_category(self.cat)])


class SearchPage(Page):
    def set_query(self, q):
        self.clear()
        res = engine.search(q)
        self.heading("🔍 Search results", f"{len(res)} calculator(s) match “{q}”")
        if not res:
            ctk.CTkLabel(self, text="No match. Try: ohm, resistor, 555, LED, gate, filter, converter…", text_color=MUTED).pack(pady=20)
            return
        g = CardGrid(self)
        g.pack(fill="x")
        g.set_cards([lambda p, c=c: calc_card(p, self.app, c) for c in res])


class HistoryPage(Page):
    @staticmethod
    def row(parent, app, h):
        r = ctk.CTkFrame(parent, corner_radius=12, fg_color=CARD, border_width=1, border_color=BORDER)
        r.pack(fill="x", pady=4, padx=2)
        c = engine.get(h["key"]) if any(x.key == h["key"] for x in REGISTRY) else None
        ctk.CTkLabel(r, text=c.icon if c else "•", width=40, height=40, corner_radius=10, fg_color=HILITE,
                     text_color=CYAN, font=F(16, "bold")).pack(side="left", padx=12, pady=10)
        box = ctk.CTkFrame(r, fg_color="transparent")
        box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(box, text=f"{h['name']}   ·   {h['ts']}", font=F(13, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(box, text=h["summary"], font=F(12), text_color=MUTED, anchor="w", justify="left", wraplength=760).pack(fill="x")
        if c:
            ctk.CTkButton(r, text="Open", width=70, height=30, fg_color=BLUE, text_color="white",
                          command=lambda: app.open_with(h["key"], h["inputs"])).pack(side="right", padx=12)

    def refresh(self):
        self.clear()
        self.heading("🕘 Calculation history", "Saved automatically every time you press Calculate")
        ctk.CTkButton(self, text="Clear all history", fg_color=DANGER, text_color="white", width=150,
                      command=self._clear).pack(anchor="w", pady=6)
        hist = self.app.storage.history(200)
        if not hist:
            ctk.CTkLabel(self, text="History is empty.", text_color=MUTED).pack(pady=20)
        for h in hist:
            self.row(self, self.app, h)

    def _clear(self):
        self.app.storage.clear_history()
        self.refresh()


class SettingsPage(Page):
    def __init__(self, app):
        super().__init__(app)
        self.heading("⚙ Settings", "Appearance and data")
        card = ctk.CTkFrame(self, corner_radius=16, fg_color=CARD, border_width=1, border_color=BORDER)
        card.pack(fill="x", pady=8)
        ctk.CTkLabel(card, text="Theme", font=F(15, "bold"), text_color=TEXT).pack(anchor="w", padx=18, pady=(16, 2))
        ctk.CTkLabel(card, text="Dark (navy/black) or Light interface – plots follow the theme.", text_color=MUTED,
                     font=F(12)).pack(anchor="w", padx=18)
        self.theme = ctk.StringVar(value=app.storage.settings["theme"])
        ctk.CTkSegmentedButton(card, values=["Dark", "Light", "System"], variable=self.theme, selected_color=BLUE,
                               command=app.set_theme).pack(anchor="w", padx=18, pady=(8, 16))
        card2 = ctk.CTkFrame(self, corner_radius=16, fg_color=CARD, border_width=1, border_color=BORDER)
        card2.pack(fill="x", pady=8)
        ctk.CTkLabel(card2, text="Data", font=F(15, "bold"), text_color=TEXT).pack(anchor="w", padx=18, pady=(16, 2))
        ctk.CTkLabel(card2, text=f"Stored in: {app.storage.dir}", text_color=MUTED, font=F(12)).pack(anchor="w", padx=18)
        row = ctk.CTkFrame(card2, fg_color="transparent")
        row.pack(anchor="w", padx=18, pady=14)
        ctk.CTkButton(row, text="Clear history", fg_color=DANGER, text_color="white",
                      command=app.storage.clear_history).pack(side="left", padx=(0, 10))
        ctk.CTkButton(row, text="Clear favourites & recent", fg_color=BLUE, text_color="white",
                      command=self._reset).pack(side="left")
        ctk.CTkLabel(self, text="ElectroCalc Pro 1.0  ·  Python · CustomTkinter · NumPy · SciPy · Matplotlib",
                     text_color=MUTED, font=F(12)).pack(anchor="w", pady=14)

    def _reset(self):
        self.app.storage.set("favourites", [])
        self.app.storage.set("recent", [])


class CalculatorPage(Page):
    def __init__(self, app, calc):
        super().__init__(app)
        self.calc, self.vars, self.last = calc, {}, None
        self.columnconfigure(1, weight=1)
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(2, 10))
        ctk.CTkButton(head, text=f"← {calc.category}", width=150, height=30, fg_color="transparent", border_width=1,
                      border_color=BORDER, text_color=TEXT, hover_color=HILITE,
                      command=lambda: app.show("cat:" + calc.category)).pack(anchor="w")
        title = ctk.CTkFrame(head, fg_color="transparent")
        title.pack(fill="x", pady=(8, 0))
        ctk.CTkLabel(title, text=calc.icon, width=52, height=52, corner_radius=14, fg_color=HILITE, text_color=CYAN,
                     font=F(22, "bold")).pack(side="left")
        tb = ctk.CTkFrame(title, fg_color="transparent")
        tb.pack(side="left", padx=12)
        ctk.CTkLabel(tb, text=calc.name, font=F(26, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(tb, text=calc.desc, font=F(13), text_color=MUTED, anchor="w").pack(fill="x")
        self.star = ctk.CTkButton(title, text="★" if app.storage.is_fav(calc.key) else "☆", width=40, height=40,
                                  fg_color="transparent", hover_color=HILITE, text_color=CYAN, font=F(22),
                                  command=self._fav)
        self.star.pack(side="right")

        self.inp = ctk.CTkFrame(self, corner_radius=18, fg_color=CARD, border_width=1, border_color=BORDER)
        self.inp.grid(row=1, column=0, sticky="new", padx=(0, 12))
        self.out = ctk.CTkFrame(self, corner_radius=18, fg_color=CARD, border_width=1, border_color=BORDER)
        self.out.grid(row=1, column=1, sticky="nsew")
        self._build_form()
        self._build_output()

    # ---------------- form
    def _build_form(self):
        ctk.CTkLabel(self.inp, text="Inputs", font=F(17, "bold"), text_color=TEXT).pack(anchor="w", padx=18, pady=(16, 0))
        ctk.CTkLabel(self.inp, text="Tip: use suffixes  p n µ(u) m k M G   e.g. 4.7k, 100n, 2.2u",
                     font=F(11), text_color=MUTED, wraplength=300, justify="left").pack(anchor="w", padx=18)
        by_key = {f.key: f for f in self.calc.fields}
        dependents = []
        for f in self.calc.fields:
            label = f.label + ("  (optional)" if f.optional and "optional" not in f.label.lower() else "")
            ctk.CTkLabel(self.inp, text=label, font=F(12), text_color=MUTED, anchor="w", wraplength=300,
                         justify="left").pack(fill="x", padx=18, pady=(10, 2))
            var = ctk.StringVar(value=f.default)
            self.vars[f.key] = var
            if f.kind == "choice":
                opts = f.options if isinstance(f.options, list) else f.options[by_key[f.parent].default]
                menu = ctk.CTkOptionMenu(self.inp, variable=var, values=opts, width=300, height=34, corner_radius=10,
                                         fg_color=CARD2, button_color=BLUE, button_hover_color=CYAN, text_color=TEXT,
                                         dropdown_fg_color=CARD2, dropdown_text_color=TEXT, dropdown_hover_color=HILITE,
                                         dynamic_resizing=False, anchor="w")
                menu.pack(padx=18)
                if f.parent:
                    dependents.append((f, menu))
            else:
                e = ctk.CTkEntry(self.inp, textvariable=var, width=300, height=36, corner_radius=10, fg_color=CARD2,
                                 border_color=BORDER, text_color=TEXT, font=F(14))
                e.pack(padx=18)
                e.bind("<Return>", lambda ev: self.calculate())
        for j, (f, menu) in enumerate(dependents):
            self._link(self.vars[f.parent], self.vars[f.key], menu, f.options, j)
        row = ctk.CTkFrame(self.inp, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=18)
        ctk.CTkButton(row, text="⚡ Calculate", height=40, corner_radius=12, font=F(14, "bold"), fg_color=CYAN,
                      hover_color=BLUE, text_color=ONACCENT, command=self.calculate).pack(fill="x")
        sub = ctk.CTkFrame(row, fg_color="transparent")
        sub.pack(fill="x", pady=(8, 0))
        ctk.CTkButton(sub, text="Reset", width=140, fg_color="transparent", border_width=1, border_color=BORDER,
                      text_color=TEXT, hover_color=HILITE, command=self.reset).pack(side="left")
        ctk.CTkButton(sub, text="Copy results", width=140, fg_color="transparent", border_width=1, border_color=BORDER,
                      text_color=TEXT, hover_color=HILITE, command=self.copy).pack(side="right")

    @staticmethod
    def _link(pvar, cvar, menu, table, idx):
        def upd(*_):
            vals = table.get(pvar.get(), [])
            if not vals:
                return
            menu.configure(values=vals)
            if cvar.get() not in vals:
                cvar.set(vals[min(idx * 2, len(vals) - 1)])
        pvar.trace_add("write", upd)

    # ---------------- output area
    def _build_output(self):
        self.out.columnconfigure(0, weight=1)
        pad = dict(padx=18, sticky="ew")
        ctk.CTkLabel(self.out, text="Results", font=F(17, "bold"), text_color=TEXT, anchor="w").grid(row=0, column=0, pady=(16, 4), **pad)
        self.res = ctk.CTkFrame(self.out, fg_color="transparent")
        self.res.grid(row=1, column=0, **pad)
        self.form_title = ctk.CTkLabel(self.out, text="Formulas", font=F(15, "bold"), text_color=TEXT, anchor="w")
        self.form_title.grid(row=2, column=0, pady=(14, 4), **pad)
        self.forms = ctk.CTkFrame(self.out, fg_color="transparent")
        self.forms.grid(row=3, column=0, **pad)
        self.step_title = ctk.CTkLabel(self.out, text="Calculation steps", font=F(15, "bold"), text_color=TEXT, anchor="w")
        self.step_title.grid(row=4, column=0, pady=(14, 4), **pad)
        self.steps = ctk.CTkTextbox(self.out, height=120, corner_radius=12, fg_color=CARD2, text_color=TEXT,
                                    font=F(13, mono=True), wrap="none", border_width=1, border_color=BORDER)
        self.steps.grid(row=5, column=0, **pad)
        self.plot_holder = ctk.CTkFrame(self.out, height=430, corner_radius=12, fg_color=CARD2)
        self.plot_holder.pack_propagate(False)
        self.plot_holder.grid(row=6, column=0, padx=18, pady=(14, 18), sticky="ew")
        self._empty("Enter your values and press  ⚡ Calculate  (or hit Enter).")

    def _empty(self, msg, error=False):
        for w in self.res.winfo_children():
            w.destroy()
        for w in self.forms.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.res, text=msg, text_color=DANGER if error else MUTED, font=F(14, "bold" if error else "normal"),
                     wraplength=520, justify="left", anchor="w").pack(fill="x", pady=10)
        for w in (self.form_title, self.forms, self.step_title, self.steps, self.plot_holder):
            w.grid_remove()

    # ---------------- actions
    def calculate(self):
        raw = {k: v.get() for k, v in self.vars.items()}
        try:
            res = engine.execute(self.calc, raw)
        except Exception as e:
            self._empty(f"⚠  {e}", error=True)
            return
        self.last = res
        self.render(res)
        summary = "  |  ".join(f"{a}: {b}" for a, b in res.rows[:3])
        self.app.storage.add_history(self.calc.key, self.calc.name, raw, summary)
        self.app.storage.push_recent(self.calc.key)

    def render(self, res):
        for w in self.res.winfo_children() + self.forms.winfo_children():
            w.destroy()
        for label, val in res.rows:
            r = ctk.CTkFrame(self.res, corner_radius=10, fg_color=CARD2)
            r.pack(fill="x", pady=3)
            ctk.CTkLabel(r, text=label, text_color=MUTED, anchor="w", font=F(13)).pack(side="left", padx=12, pady=8)
            ctk.CTkLabel(r, text=val, text_color=CYAN, font=F(15, "bold"), anchor="e", justify="right",
                         wraplength=380).pack(side="right", padx=12)
        if res.formulas:
            self.form_title.grid()
            self.forms.grid()
            for f in res.formulas:
                chip = ctk.CTkFrame(self.forms, corner_radius=8, fg_color=HILITE)
                chip.pack(fill="x", pady=2)
                ctk.CTkLabel(chip, text=f, text_color=CYAN, font=F(13, "bold", mono=True), anchor="w",
                             justify="left").pack(fill="x", padx=12, pady=6)
        else:
            self.form_title.grid_remove()
            self.forms.grid_remove()
        if res.steps:
            self.step_title.grid()
            self.steps.grid()
            self.steps.configure(height=max(70, min(320, 23 * len(res.steps) + 18)), state="normal")
            self.steps.delete("1.0", "end")
            self.steps.insert("end", "\n".join(res.steps))
            self.steps.configure(state="disabled")
        else:
            self.step_title.grid_remove()
            self.steps.grid_remove()
        if res.plot:
            self.plot_holder.grid()
            draw_plot(self.plot_holder, res.plot)
        else:
            self.plot_holder.grid_remove()

    def redraw_plot(self):
        if self.last is not None and self.last.plot:
            draw_plot(self.plot_holder, self.last.plot)

    def reset(self):
        for f in self.calc.fields:
            self.vars[f.key].set(f.default)
        self.last = None
        self._empty("Inputs reset. Press ⚡ Calculate.")

    def set_inputs(self, inputs):
        for k, v in inputs.items():
            if k in self.vars:
                self.vars[k].set(v)

    def copy(self):
        if not self.last:
            return
        text = f"{self.calc.name}\n" + "\n".join(f"{a}: {b}" for a, b in self.last.rows)
        self.clipboard_clear()
        self.clipboard_append(text)

    def _fav(self):
        self.star.configure(text="★" if self.app.storage.toggle_fav(self.calc.key) else "☆")


# ------------------------------------------------------------------ main window
class App(ctk.CTk):
    def __init__(self):
        self.storage = Storage()
        ctk.set_appearance_mode(self.storage.settings["theme"])
        ctk.set_default_color_theme("blue")
        super().__init__(fg_color=BG)
        self.title("ElectroCalc Pro – Electronic Engineering Toolkit")
        self.geometry("1360x840")
        self.minsize(1060, 680)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.pages, self.current, self.current_key, self._anim_token = {}, None, None, 0
        self._build_sidebar()
        self._build_main()
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.show("dashboard")

    # ---------------- layout
    def _build_sidebar(self):
        side = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color=SIDE)
        side.grid(row=0, column=0, sticky="ns")
        side.grid_propagate(False)
        logo = ctk.CTkFrame(side, fg_color="transparent")
        logo.pack(fill="x", padx=16, pady=(20, 14))
        ctk.CTkLabel(logo, text="⚡", width=44, height=44, corner_radius=12, fg_color=BLUE, text_color="white",
                     font=F(22)).pack(side="left")
        box = ctk.CTkFrame(logo, fg_color="transparent")
        box.pack(side="left", padx=10)
        ctk.CTkLabel(box, text="ElectroCalc Pro", font=F(17, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(box, text="Electronics Toolkit", font=F(11), text_color=CYAN, anchor="w").pack(fill="x")
        self.nav = {}

        def add(key, icon, text):
            b = ctk.CTkButton(side, text=f"  {icon}   {text}", anchor="w", height=38, corner_radius=10, font=F(14),
                              fg_color="transparent", text_color=TEXT, hover_color=HILITE,
                              command=lambda: self.show(key))
            b.pack(fill="x", padx=12, pady=2)
            self.nav[key] = b

        add("dashboard", "🏠", "Dashboard")
        ctk.CTkLabel(side, text="CALCULATORS", font=F(11, "bold"), text_color=MUTED, anchor="w").pack(fill="x", padx=20, pady=(14, 2))
        for n, i, _ in CATEGORIES:
            add("cat:" + n, i, n)
        ctk.CTkLabel(side, text="SYSTEM", font=F(11, "bold"), text_color=MUTED, anchor="w").pack(fill="x", padx=20, pady=(14, 2))
        add("history", "🕘", "History")
        add("settings", "⚙", "Settings")

    def _build_main(self):
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=1, sticky="nsew", padx=(16, 16), pady=(14, 10))
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)
        top = ctk.CTkFrame(main, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top.grid_columnconfigure(0, weight=1)
        self.search_var = ctk.StringVar()
        self.search = ctk.CTkEntry(top, textvariable=self.search_var, height=42, corner_radius=21, fg_color=CARD,
                                   border_color=BORDER, text_color=TEXT, font=F(14),
                                   placeholder_text="🔍  Search calculators…  (ohm, 555, LED, gate, converter)")
        self.search.grid(row=0, column=0, sticky="ew", padx=(0, 14))
        self.search.bind("<KeyRelease>", self._on_search)
        self.search.bind("<Escape>", lambda e: (self.search_var.set(""), self.show("dashboard")))
        self.theme_sw = ctk.CTkSwitch(top, text="Light mode", progress_color=CYAN, text_color=TEXT,
                                      command=lambda: self.set_theme("Light" if self.theme_sw.get() else "Dark"))
        self.theme_sw.grid(row=0, column=1)
        if self.storage.settings["theme"] == "Light":
            self.theme_sw.select()
        self.content = ctk.CTkFrame(main, fg_color="transparent")
        self.content.grid(row=1, column=0, sticky="nsew")

    # ---------------- navigation
    def _page(self, key):
        if key not in self.pages:
            if key == "dashboard":
                p = DashboardPage(self)
            elif key == "history":
                p = HistoryPage(self)
            elif key == "settings":
                p = SettingsPage(self)
            elif key == "search":
                p = SearchPage(self)
            elif key.startswith("cat:"):
                p = CategoryPage(self, key[4:])
            else:
                p = CalculatorPage(self, engine.get(key[5:]))
            self.pages[key] = p
        return self.pages[key]

    def show(self, key, keep_search=False):
        if not keep_search and self.search_var.get():
            self.search_var.set("")
        page = self._page(key)
        if self.current is not None and self.current is not page:
            self.current.place_forget()
        page.refresh()
        self.current, self.current_key = page, key
        if key.startswith("calc:"):
            nav = "cat:" + engine.get(key[5:]).category
        else:
            nav = key
        for k, b in self.nav.items():
            b.configure(fg_color=("#CFE3FF", "#12315F") if k == nav else "transparent",
                        text_color=CYAN if k == nav else TEXT)
        try:
            page._parent_canvas.yview_moveto(0)
        except Exception:
            pass
        self._anim_token += 1
        self._slide(page, 0, self._anim_token)

    def _slide(self, page, step, token, steps=9):
        if token != self._anim_token:
            return
        if step >= steps:
            page.place(relx=0, rely=0, relwidth=1, relheight=1)
            return
        t = step / steps
        ease = 1 - (1 - t) ** 3
        page.place(relx=0.045 * (1 - ease), rely=0, relwidth=1, relheight=1)
        self.after(14, lambda: self._slide(page, step + 1, token, steps))

    def open_with(self, key, inputs):
        self.show("calc:" + key)
        page = self.pages["calc:" + key]
        page.set_inputs(inputs)
        page.calculate()

    def _on_search(self, _):
        q = self.search_var.get().strip()
        if not q:
            self.show("dashboard", keep_search=True)
            return
        self._page("search").set_query(q)
        self.show("search", keep_search=True)

    def set_theme(self, mode):
        ctk.set_appearance_mode(mode)
        self.storage.set("theme", mode)
        if mode == "Light":
            self.theme_sw.select()
        else:
            self.theme_sw.deselect()
        sp = self.pages.get("settings")
        if sp:
            sp.theme.set(mode)
        for p in self.pages.values():
            if isinstance(p, CalculatorPage):
                p.redraw_plot()


if __name__ == "__main__":
    App().mainloop()
