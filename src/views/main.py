import os
import sqlite3
import shutil
import sys
import uuid
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from src.controllers.DisciplineManager import DisciplineManager
from src.controllers.DisciplineManager import MAX_POINTS_PER_DISCIPLINE
from src.views.auth import AuthScreen
from src.data.StorageSQLite import StorageSQLite
from src.models.Discipline import Discipline
from src.app_paths import app_data_dir, resource_path


APP_DATA_DIR = app_data_dir()
DATABASE_FILE = APP_DATA_DIR / "mygrades.db"
LEGACY_DATA_FILES = [resource_path("dados.json")]
if getattr(sys, "frozen", False):
    LEGACY_DATA_FILES[:0] = [
        APP_DATA_DIR / "dados.json",
        Path(sys.executable).resolve().parent / "dados.json",
    ]
LEGACY_DATA_FILES = list(dict.fromkeys(LEGACY_DATA_FILES))
MATERIALS_DIR = APP_DATA_DIR / "data" / "materiais"

COLORS = {
    "background": "#f6f7f8",
    "surface": "#ffffff",
    "sidebar": "#eef1f4",
    "sidebar_muted": "#687386",
    "text": "#263244",
    "muted": "#748093",
    "primary": "#4d79a8",
    "primary_dark": "#3e668f",
    "border": "#e5e9ee",
    "green": "#4d8a76",
    "red": "#b86b70",
    "soft": "#e8eff6",
    "nav_active": "#dfe8f1",
}

ASSESSMENT_TYPES = (
    "Mini Teste",
    "Teste",
    "Trabalho Laboratorial",
    "Trabalho de investigação",
    "Projecto final",
    "Opcional",
)

ICON_STROKES = {
    "dashboard": (("line", (3, 10, 12, 3, 21, 10)), ("line", (6, 9, 6, 20, 18, 20, 18, 9)),
                  ("line", (10, 20, 10, 14, 14, 14, 14, 20))),
    "courses": (("line", (4, 4, 20, 4, 20, 20, 4, 20, 4, 4)),
                ("line", (8, 4, 8, 20)), ("line", (11, 9, 17, 9)), ("line", (11, 13, 17, 13))),
    "materials": (("line", (3, 7, 9, 7, 11, 9, 21, 9, 21, 19, 3, 19, 3, 7)),
                  ("line", (3, 10, 21, 10))),
    "search": (("oval", (3, 3, 15, 15)), ("line", (13, 13, 21, 21))),
    "save": (("line", (4, 3, 18, 3, 21, 6, 21, 21, 3, 21, 3, 3)),
             ("line", (7, 3, 7, 9, 16, 9, 16, 3)), ("line", (7, 21, 7, 14, 17, 14, 17, 21))),
    "plus": (("line", (12, 4, 12, 20)), ("line", (4, 12, 20, 12))),
    "chart": (("line", (3, 20, 21, 20)), ("line", (5, 18, 5, 12)),
              ("line", (10, 18, 10, 7)), ("line", (15, 18, 15, 10)),
              ("line", (20, 18, 20, 4))),
    "grade": (("line", (12, 3, 14.7, 8.5, 21, 9.4, 16.5, 13.8, 17.6, 20, 12, 17, 6.4, 20, 7.5, 13.8, 3, 9.4, 9.3, 8.5, 12, 3)),),
    "points": (("oval", (3, 5, 12, 14)), ("oval", (12, 10, 21, 19)),
               ("line", (7, 8, 7, 11)), ("line", (16, 13, 16, 16))),
    "file": (("line", (6, 3, 15, 3, 20, 8, 20, 21, 6, 21, 6, 3)),
             ("line", (15, 3, 15, 8, 20, 8)), ("line", (9, 13, 17, 13)), ("line", (9, 17, 17, 17))),
    "upload": (("line", (12, 15, 12, 3)), ("line", (7, 8, 12, 3, 17, 8)),
               ("line", (4, 15, 4, 20, 20, 20, 20, 15))),
    "open": (("line", (13, 4, 20, 4, 20, 11)), ("line", (20, 4, 11, 13)),
             ("line", (18, 13, 18, 20, 4, 20, 4, 6, 11, 6))),
    "edit": (("line", (4, 17, 3, 21, 7, 20, 19, 8, 15, 4, 4, 17)),
             ("line", (13, 6, 17, 10))),
    "delete": (("line", (4, 7, 20, 7)), ("line", (9, 7, 9, 4, 15, 4, 15, 7)),
               ("line", (6, 7, 7, 20, 17, 20, 18, 7)), ("line", (10, 10, 10, 17)),
               ("line", (14, 10, 14, 17))),
    "clear": (("oval", (3, 3, 21, 21)), ("line", (8, 8, 16, 16)),
              ("line", (16, 8, 8, 16))),
    "cancel": (("line", (5, 5, 19, 19)), ("line", (19, 5, 5, 19))),
}


class DisciplineApp:
    def __init__(self, master):
        self.master = master
        self.master.title("MyGrades | Gestor académico")
        self.master.geometry("1320x840")
        self.master.minsize(1080, 720)
        self.master.configure(bg=COLORS["background"])

        self.manager = DisciplineManager()
        self.page = "dashboard"
        self.selected_course = None
        self.assessment_edit_index = None
        self.material_course = None
        self.nav_buttons = {}
        self.storage = StorageSQLite(DATABASE_FILE)
        self.logo_image = tk.PhotoImage(
            file=str(resource_path("src", "assets", "isutc_logo.png")),
        )

        self._configure_styles()
        self._build_shell()
        self._load_data()
        self.show_page("dashboard")
        self.master.protocol("WM_DELETE_WINDOW", self._close)

    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=COLORS["surface"],
            fieldbackground=COLORS["surface"],
            foreground=COLORS["text"],
            rowheight=38,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=COLORS["background"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(10, 9),
        )
        style.map("Treeview", background=[("selected", COLORS["soft"])],
                  foreground=[("selected", COLORS["primary_dark"])])
        style.configure(
            "Primary.TButton",
            background=COLORS["primary"],
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            padding=(15, 11),
            borderwidth=0,
        )
        style.map("Primary.TButton", background=[("active", COLORS["primary_dark"])])
        style.configure(
            "Secondary.TButton",
            background=COLORS["surface"],
            foreground=COLORS["text"],
            font=("Segoe UI", 9, "bold"),
            padding=(12, 9),
            borderwidth=1,
        )
        style.map("Secondary.TButton", background=[("active", COLORS["soft"])])
        style.configure(
            "Quiet.TButton",
            background=COLORS["surface"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            padding=(10, 8),
            borderwidth=0,
        )
        style.map("Quiet.TButton", foreground=[("active", COLORS["primary"])])
        style.configure(
            "TCombobox",
            fieldbackground=COLORS["surface"],
            background=COLORS["surface"],
            foreground=COLORS["text"],
            arrowcolor=COLORS["muted"],
            padding=(8, 8),
            bordercolor=COLORS["border"],
            lightcolor=COLORS["border"],
            darkcolor=COLORS["border"],
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", COLORS["surface"])],
            foreground=[("readonly", COLORS["text"])],
            selectbackground=[("readonly", COLORS["surface"])],
            selectforeground=[("readonly", COLORS["text"])],
        )

    def _icon(self, parent, name, size=20, color=None, background=None):
        color = color or COLORS["muted"]
        background = background or COLORS["surface"]
        canvas = tk.Canvas(
            parent, width=size, height=size, bg=background, highlightthickness=0, bd=0,
        )
        self._redraw_icon(canvas, name, color)
        return canvas

    def _redraw_icon(self, canvas, name, color):
        canvas.delete("all")
        scale = canvas.winfo_reqwidth() / 24
        for kind, coordinates in ICON_STROKES[name]:
            scaled = tuple(value * scale for value in coordinates)
            if kind == "line":
                canvas.create_line(
                    *scaled, fill=color, width=max(1.5, scale * 1.8),
                    capstyle=tk.ROUND, joinstyle=tk.ROUND,
                )
            else:
                canvas.create_oval(
                    *scaled, outline=color, width=max(1.5, scale * 1.8),
                )

    def _icon_action(self, parent, text, icon, command, primary=False, padding=10):
        background = COLORS["primary"] if primary else COLORS["surface"]
        foreground = "white" if primary else COLORS["text"]
        frame = tk.Frame(
            parent, bg=background, cursor="hand2",
            highlightbackground=COLORS["primary"] if primary else COLORS["border"],
            highlightthickness=1,
        )
        symbol = self._icon(
            frame, icon, size=17,
            color="white" if primary else COLORS["primary"],
            background=background,
        )
        symbol.grid(row=0, column=0, padx=(padding, 7), pady=padding, sticky="e")
        label = tk.Label(
            frame, text=text, bg=background, fg=foreground,
            font=("Segoe UI", 9, "bold"), cursor="hand2",
        )
        label.grid(row=0, column=1, padx=(0, padding), pady=padding, sticky="w")
        frame.grid_columnconfigure(1, weight=1)
        frame.icon_widget = symbol
        frame.text_widget = label
        frame.enabled = True

        def dispatch():
            if frame.enabled:
                command()

        def set_hover(active):
            if not frame.enabled:
                return
            hover = COLORS["primary_dark"] if primary and active else (
                COLORS["soft"] if active else background
            )
            frame.configure(bg=hover)
            symbol.configure(bg=hover)
            label.configure(bg=hover)

        for widget in (frame, symbol, label):
            widget.bind("<Button-1>", lambda _event: dispatch())
            widget.bind(
                "<Enter>",
                lambda _event: set_hover(True),
            )
            widget.bind(
                "<Leave>",
                lambda _event: set_hover(False),
            )
        def set_enabled(enabled):
            frame.enabled = enabled
            text_color = foreground if enabled else COLORS["muted"]
            icon_color = ("white" if primary else COLORS["primary"]) if enabled else COLORS["muted"]
            frame.configure(bg=background if enabled else COLORS["background"])
            label.configure(
                bg=background if enabled else COLORS["background"],
                fg=text_color,
                cursor="hand2" if enabled else "arrow",
            )
            symbol.configure(bg=background if enabled else COLORS["background"])
            self._redraw_icon(symbol, icon, icon_color)

        frame.set_enabled = set_enabled
        return frame

    def _build_shell(self):
        self.sidebar = tk.Frame(self.master, bg=COLORS["sidebar"], width=246)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(
            self.sidebar, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        brand.pack(fill="x", padx=2, pady=(22, 10))
        tk.Label(brand, image=self.logo_image, bg=COLORS["surface"], bd=0).pack(
            fill="x", pady=5,
        )
        tk.Label(
            self.sidebar, text="GESTOR ACADÉMICO", bg=COLORS["sidebar"],
            fg=COLORS["sidebar_muted"], font=("Segoe UI", 8, "bold"),
        ).pack(anchor="center", pady=(0, 27))

        tk.Label(self.sidebar, text="ESPAÇO DE TRABALHO", bg=COLORS["sidebar"],
                 fg="#647084", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=25, pady=(0, 11))
        for key, label, icon_name in (
            ("dashboard", "Visão geral", "dashboard"),
            ("courses", "Cadeiras", "courses"),
            ("materials", "Fichas e materiais", "materials"),
        ):
            button_frame = tk.Frame(
                self.sidebar, bg=COLORS["sidebar"], cursor="hand2",
            )
            button_frame.pack(fill="x", padx=12, pady=3)
            button_frame.grid_columnconfigure(1, weight=1)
            icon_canvas = self._icon(
                button_frame, icon_name, color=COLORS["sidebar_muted"],
                background=COLORS["sidebar"],
            )
            icon_canvas.grid(row=0, column=0, padx=(15, 12), pady=12, sticky="w")
            label_widget = tk.Label(
                button_frame, text=label, anchor="w", bg=COLORS["sidebar"],
                fg=COLORS["sidebar_muted"], cursor="hand2",
                font=("Segoe UI", 10, "bold"),
            )
            label_widget.grid(row=0, column=1, sticky="ew", pady=12)
            for widget in (button_frame, icon_canvas, label_widget):
                widget.bind("<Button-1>", lambda _event, page=key: self.show_page(page))
            self.nav_buttons[key] = (button_frame, icon_canvas, label_widget, icon_name)

        footer = tk.Frame(self.sidebar, bg="#e4e9ee")
        footer.pack(side="bottom", fill="x", padx=14, pady=18)
        tk.Label(footer, text="Os teus dados ficam no teu dispositivo.",
                 bg="#e4e9ee", fg=COLORS["sidebar_muted"],
                 font=("Segoe UI", 8), wraplength=175, justify="left").pack(
                     anchor="w", padx=12, pady=12)

        self.main_area = tk.Frame(self.master, bg=COLORS["background"])
        self.main_area.pack(side="left", fill="both", expand=True)

        header = tk.Frame(self.main_area, bg=COLORS["surface"], height=72)
        header.pack(fill="x")
        header.pack_propagate(False)
        self.page_heading = tk.Label(header, text="", bg=COLORS["surface"],
                                     fg=COLORS["text"], font=("Segoe UI", 18, "bold"))
        self.page_heading.pack(side="left", padx=30)
        self.status_label = tk.Label(header, text="Dados locais", bg=COLORS["surface"],
                                     fg=COLORS["muted"], font=("Segoe UI", 9))
        self.status_label.pack(side="right", padx=(8, 24))
        self._icon_action(
            header, "Guardar agora", "save", self._save_data, padding=8,
        ).pack(side="right", padx=20, pady=11)

        self.content = tk.Frame(self.main_area, bg=COLORS["background"])
        self.content.pack(fill="both", expand=True, padx=28, pady=24)

    def _load_data(self):
        try:
            for legacy_file in LEGACY_DATA_FILES:
                if self.storage.import_json(legacy_file):
                    break
            for item in self.storage.load_data():
                discipline = Discipline(
                    item["name"],
                    item["max_points"],
                    item.get("code", ""),
                    item.get("assessments", []),
                    item.get("materials", []),
                )
                self.manager.disciplines.append(discipline)
        except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
            messagebox.showerror("Erro ao carregar dados", str(error), parent=self.master)

    def _save_data(self):
        try:
            self.storage.save_data(self.manager.disciplines)
        except (OSError, TypeError, ValueError, sqlite3.Error) as error:
            messagebox.showerror("Erro ao guardar", str(error), parent=self.master)
            return False
        self.status_label.configure(text="Guardado na base de dados local")
        return True

    def _close(self):
        if self._save_data():
            self.master.destroy()

    def show_page(self, page):
        self.page = page
        for key, (frame, icon_canvas, label_widget, icon_name) in self.nav_buttons.items():
            active = key == page
            background = COLORS["nav_active"] if active else COLORS["sidebar"]
            foreground = COLORS["text"] if active else COLORS["sidebar_muted"]
            frame.configure(bg=background)
            label_widget.configure(bg=background, fg=foreground)
            icon_canvas.configure(bg=background)
            self._redraw_icon(icon_canvas, icon_name, foreground)
        for child in self.content.winfo_children():
            child.destroy()

        if page == "dashboard":
            self.page_heading.configure(text="Visão geral")
            self._render_dashboard()
        elif page == "courses":
            self.page_heading.configure(text="Minhas cadeiras")
            self._render_courses()
        else:
            self.page_heading.configure(text="Fichas e materiais")
            self._render_materials()

    def _card(self, parent, title, value, note, accent=COLORS["primary"], icon="grade"):
        card = tk.Frame(parent, bg=COLORS["surface"], highlightbackground=COLORS["border"],
                        highlightthickness=1)
        tk.Frame(card, bg=accent, height=3).pack(fill="x")
        body = tk.Frame(card, bg=COLORS["surface"])
        body.pack(fill="both", expand=True, padx=18, pady=15)
        title_row = tk.Frame(body, bg=COLORS["surface"])
        title_row.pack(fill="x")
        tk.Label(title_row, text=title.upper(), bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).pack(side="left", anchor="w")
        icon_bg = tk.Frame(title_row, bg=COLORS["soft"])
        icon_bg.pack(side="right")
        self._icon(icon_bg, icon, size=17, color=accent, background=COLORS["soft"]).pack(
            padx=6, pady=6,
        )
        tk.Label(body, text=value, bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", pady=(7, 0))
        tk.Label(body, text=note, bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 0))
        return card

    def _render_dashboard(self):
        courses = self.manager.disciplines
        average = (sum(course.calculate_provisional_pts() for course in courses) / len(courses)) if courses else 0
        assessments = sum(len(course.points) for course in courses)
        materials = sum(len(course.materials) for course in courses)

        tk.Label(self.content, text="O teu semestre, num só lugar.",
                 bg=COLORS["background"], fg=COLORS["muted"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 17))
        cards = tk.Frame(self.content, bg=COLORS["background"])
        cards.pack(fill="x")
        for column, args in enumerate((
            ("Cadeiras", str(len(courses)), "No teu semestre", COLORS["primary"], "courses"),
            ("Média provisória", f"{average:.1f}/20", "Média das cadeiras registadas", COLORS["green"], "grade"),
            ("Avaliações", str(assessments), "Notas lançadas", COLORS["primary"], "chart"),
            ("Pontos por cadeira", f"{MAX_POINTS_PER_DISCIPLINE}",
             "Conversão da nota para 0–20", COLORS["green"], "points"),
        )):
            card = self._card(cards, *args)
            card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 8, 0))
            cards.grid_columnconfigure(column, weight=1, uniform="stats")

        lower = tk.Frame(self.content, bg=COLORS["background"])
        lower.pack(fill="both", expand=True, pady=(20, 0))
        performance = tk.Frame(lower, bg=COLORS["surface"],
                               highlightbackground=COLORS["border"], highlightthickness=1)
        performance.pack(side="left", fill="both", expand=True)
        tk.Label(performance, text="Desempenho por cadeira", bg=COLORS["surface"],
                 fg=COLORS["text"], font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(18, 3))
        tk.Label(performance, text="Média provisória calculada numa escala de 0 a 20",
                 bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 9)).pack(anchor="w", padx=20)
        self.chart = tk.Canvas(performance, bg=COLORS["surface"], highlightthickness=0, height=310)
        self.chart.pack(fill="both", expand=True, padx=18, pady=15)
        self.chart.bind("<Configure>", lambda _event: self._draw_chart())
        self._draw_chart()

        quick = tk.Frame(lower, bg=COLORS["surface"], width=240,
                         highlightbackground=COLORS["border"], highlightthickness=1)
        quick.pack(side="left", fill="y", padx=(16, 0))
        quick.pack_propagate(False)
        tk.Label(quick, text="Acesso rápido", bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(18, 15))
        self._icon_action(
            quick, "Adicionar cadeira", "plus", self._start_new_course, primary=True,
        ).pack(fill="x", padx=17, pady=5)
        self._icon_action(
            quick, "Ver fichas e materiais", "materials",
            lambda: self.show_page("materials"),
        ).pack(fill="x", padx=17, pady=5)
        tk.Label(quick, text="Dica", bg=COLORS["surface"], fg=COLORS["primary"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18, pady=(26, 5))
        tk.Label(quick, text=f"Fichas e documentos guardados: {materials}. Regista as avaliações para acompanhar a tua média.",
                 bg=COLORS["surface"], fg=COLORS["muted"], wraplength=195, justify="left",
                 font=("Segoe UI", 9)).pack(anchor="w", padx=18)

    def _draw_chart(self):
        if not hasattr(self, "chart") or not self.chart.winfo_exists():
            return
        canvas = self.chart
        canvas.delete("all")
        width = max(canvas.winfo_width(), 420)
        height = max(canvas.winfo_height(), 250)
        left, right, top, bottom = 38, width - 18, 20, height - 38
        plot_height = bottom - top
        for value in (0, 5, 10, 15, 20):
            y = bottom - (value / 20) * plot_height
            canvas.create_line(left, y, right, y, fill=COLORS["border"])
            canvas.create_text(left - 12, y, text=str(value), fill=COLORS["muted"],
                               font=("Segoe UI", 8), anchor="e")
        courses = self.manager.disciplines
        if not courses:
            canvas.create_text(width / 2, height / 2, text="Adiciona uma cadeira para ver o teu desempenho",
                               fill=COLORS["muted"], font=("Segoe UI", 10))
            return
        slot = (right - left) / len(courses)
        bar_width = min(42, slot * 0.56)
        for index, course in enumerate(courses):
            score = max(0, min(20, course.calculate_provisional_pts()))
            center = left + slot * (index + 0.5)
            y = bottom - (score / 20) * plot_height
            canvas.create_rectangle(center - bar_width / 2, y, center + bar_width / 2, bottom,
                                    fill=COLORS["primary"], outline="")
            canvas.create_text(center, y - 11, text=str(score), fill=COLORS["text"],
                               font=("Segoe UI", 8, "bold"))
            label = course.code or course.name
            if len(label) > 11:
                label = label[:10] + "…"
            canvas.create_text(center, bottom + 17, text=label, fill=COLORS["muted"],
                               font=("Segoe UI", 8))

    def _render_courses(self):
        toolbar = tk.Frame(self.content, bg=COLORS["background"])
        toolbar.pack(fill="x", pady=(0, 15))
        tk.Label(toolbar, text="Acompanha as tuas unidades curriculares e respetivas notas.",
                 bg=COLORS["background"], fg=COLORS["muted"],
                 font=("Segoe UI", 10)).pack(side="left")
        self._icon_action(
            toolbar, "Nova cadeira", "plus", self._start_new_course, primary=True,
        ).pack(side="right")

        layout = tk.Frame(self.content, bg=COLORS["background"])
        layout.pack(fill="both", expand=True)
        left = tk.Frame(layout, bg=COLORS["surface"], width=285,
                        highlightbackground=COLORS["border"], highlightthickness=1)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        tk.Label(left, text="CADEIRAS", bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=17, pady=(18, 3))
        tk.Label(left, text="Seleciona uma para ver os detalhes",
                 bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 8)).pack(anchor="w", padx=17, pady=(0, 12))
        search_wrap = tk.Frame(left, bg=COLORS["surface"])
        search_wrap.pack(fill="x", padx=12, pady=(0, 10))
        self._icon(search_wrap, "search", size=16, background=COLORS["background"]).pack(
            side="left", padx=(7, 5),
        )
        self.course_search = tk.Entry(
            search_wrap, relief="flat", bg=COLORS["background"], fg=COLORS["text"],
            font=("Segoe UI", 9), highlightthickness=1,
            highlightbackground=COLORS["border"], highlightcolor=COLORS["primary"],
        )
        self.course_search.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 3))
        self.course_search.insert(0, "Procurar cadeira")
        self.course_search.configure(fg=COLORS["muted"])
        self.course_search.bind("<FocusIn>", self._clear_search_hint)
        self.course_search.bind("<FocusOut>", self._restore_search_hint)
        self.course_search.bind("<KeyRelease>", self._filter_courses)
        self.course_list = tk.Listbox(
            left, bg=COLORS["surface"], fg=COLORS["text"], selectbackground=COLORS["soft"],
            selectforeground=COLORS["primary_dark"], activestyle="none", bd=0,
            highlightthickness=0, font=("Segoe UI", 10), exportselection=False,
        )
        self.course_list.pack(fill="both", expand=True, padx=9, pady=(0, 10))
        self.course_list.bind("<<ListboxSelect>>", self._select_course)
        self.course_indices = []
        self._refresh_course_list()

        self.course_detail = tk.Frame(layout, bg=COLORS["surface"],
                                      highlightbackground=COLORS["border"], highlightthickness=1)
        self.course_detail.pack(side="left", fill="both", expand=True, padx=(15, 0))
        self._render_course_detail()

    def _refresh_course_list(self):
        self.course_list.delete(0, tk.END)
        query = self.course_search.get().strip().casefold()
        if query == "procurar cadeira":
            query = ""
        self.course_indices = []
        for index, course in enumerate(self.manager.disciplines):
            if query and query not in course.name.casefold() and query not in course.code.casefold():
                continue
            code = f"  ·  {course.code}" if course.code else ""
            self.course_list.insert(tk.END, f"{course.name}{code}")
            self.course_indices.append(index)
        if self.selected_course not in self.course_indices:
            self.selected_course = self.course_indices[0] if self.course_indices else None
        if self.selected_course in self.course_indices:
            self.course_list.selection_set(self.course_indices.index(self.selected_course))

    def _filter_courses(self, _event=None):
        self._refresh_course_list()
        self._render_course_detail()

    def _clear_search_hint(self, _event=None):
        if self.course_search.get() == "Procurar cadeira":
            self.course_search.delete(0, tk.END)
            self.course_search.configure(fg=COLORS["text"])

    def _restore_search_hint(self, _event=None):
        if not self.course_search.get():
            self.course_search.insert(0, "Procurar cadeira")
            self.course_search.configure(fg=COLORS["muted"])
            self._filter_courses()

    def _select_course(self, _event=None):
        selection = self.course_list.curselection()
        if not selection:
            return
        self.selected_course = self.course_indices[selection[0]]
        self.assessment_edit_index = None
        self._render_course_detail()

    def _render_course_detail(self):
        for child in self.course_detail.winfo_children():
            child.destroy()
        if self.selected_course is None or self.selected_course >= len(self.manager.disciplines):
            self.selected_course = None
            has_courses = bool(self.manager.disciplines)
            title = "Nenhuma cadeira encontrada" if has_courses else "Ainda não tens cadeiras"
            subtitle = (
                "Experimenta outro nome ou código na pesquisa."
                if has_courses else
                "Cria uma cadeira para acompanhar as tuas notas e materiais."
            )
            tk.Label(self.course_detail, text=title,
                     bg=COLORS["surface"], fg=COLORS["muted"],
                     font=("Segoe UI", 12)).pack(expand=True)
            tk.Label(self.course_detail, text=subtitle,
                     bg=COLORS["surface"], fg=COLORS["muted"],
                     font=("Segoe UI", 9)).pack(pady=(0, 25))
            return

        course = self.manager.disciplines[self.selected_course]
        self.course_detail.grid_columnconfigure(0, weight=1)
        self.course_detail.grid_rowconfigure(3, weight=1)
        header = tk.Frame(self.course_detail, bg=COLORS["surface"])
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(17, 10))
        title_area = tk.Frame(header, bg=COLORS["surface"])
        title_area.pack(side="left", fill="x", expand=True)
        tk.Label(title_area, text=course.name, bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 16, "bold")).pack(anchor="w")
        tk.Label(title_area, text=f"{course.code or 'Sem código'}  ·  Escala de pontos: 0–{MAX_POINTS_PER_DISCIPLINE}",
                 bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))
        self._icon_action(
            header, "Editar", "edit", lambda: self._show_course_form(editing=True),
        ).pack(side="right", padx=(7, 0))
        self._icon_action(
            header, "Apagar", "delete", self._delete_course,
        ).pack(side="right")

        stats = tk.Frame(self.course_detail, bg=COLORS["surface"])
        stats.grid(row=1, column=0, sticky="ew", padx=20, pady=(5, 15))
        values = (
            ("MÉDIA PROVISÓRIA", f"{course.calculate_provisional_pts()}/20"),
            ("PONTOS ACUMULADOS", f"{course.accumulated_pts:g}/{MAX_POINTS_PER_DISCIPLINE}"),
            ("PARA CHEGAR A 10", f"{course.calculate_min_missing_pts():g} pts"),
        )
        for index, (label, value) in enumerate(values):
            item = tk.Frame(stats, bg="#f8f9fa", highlightbackground=COLORS["border"],
                            highlightthickness=1)
            item.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 8, 0))
            stats.grid_columnconfigure(index, weight=1)
            tk.Label(item, text=label, bg="#f8f9fa", fg=COLORS["muted"],
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(10, 2))
            tk.Label(item, text=value, bg="#f8f9fa", fg=COLORS["text"],
                     font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=12, pady=(0, 10))

        assessment_heading = tk.Frame(self.course_detail, bg=COLORS["surface"])
        assessment_heading.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 9))
        assessment_title = tk.Frame(assessment_heading, bg=COLORS["surface"])
        assessment_title.pack(fill="x")
        tk.Label(assessment_title, text="Avaliações", bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        self.assessment_count = tk.Label(
            assessment_title, text=f"{len(course.points)} registo(s)",
            bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 9),
        )
        self.assessment_count.pack(side="right")
        tk.Label(assessment_heading, text="Seleciona uma linha para editar ou remover.",
                 bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(3, 0))
        table_frame = tk.Frame(self.course_detail, bg=COLORS["surface"])
        table_frame.grid(row=3, column=0, sticky="nsew", padx=20)
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)
        self.assessment_table = ttk.Treeview(
            table_frame, columns=("type", "points"), show="headings", selectmode="browse",
            height=7,
        )
        self.assessment_table.heading("type", text="AVALIAÇÃO")
        self.assessment_table.heading("points", text="PONTOS")
        self.assessment_table.column("type", anchor="w", width=360, stretch=True)
        self.assessment_table.column("points", anchor="center", width=120, stretch=False)
        self.assessment_table.grid(row=0, column=0, sticky="nsew")
        table_scroll = ttk.Scrollbar(table_frame, orient="vertical",
                                     command=self.assessment_table.yview)
        table_scroll.grid(row=0, column=1, sticky="ns")
        self.assessment_table.configure(yscrollcommand=table_scroll.set)
        self.assessment_empty = tk.Label(
            table_frame, text="Ainda não há notas nesta cadeira.\nAdiciona uma avaliação no formulário abaixo.",
            bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 10),
            justify="center",
        )
        if not course.points:
            self.assessment_empty.place(relx=0.5, rely=0.5, anchor="center")
        for index, assessment in enumerate(course.points):
            self.assessment_table.insert(
                "", "end", iid=str(index),
                values=(assessment["Type"], f'{assessment["points"]:g}'),
                tags=("even" if index % 2 == 0 else "odd",),
            )
        self.assessment_table.tag_configure("even", background="#ffffff")
        self.assessment_table.tag_configure("odd", background="#f7f9fb")
        self.assessment_table.bind("<<TreeviewSelect>>", self._load_assessment_form)

        form = tk.Frame(self.course_detail, bg="#f8f9fa",
                        highlightbackground=COLORS["border"], highlightthickness=1)
        form.grid(row=4, column=0, sticky="ew", padx=20, pady=(14, 18))
        form_body = tk.Frame(form, bg="#f8f9fa")
        form_body.pack(fill="x", padx=15, pady=13)
        tk.Label(form_body, text="REGISTAR NOTA", bg="#f8f9fa", fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=0, columnspan=3,
                                                   sticky="w", pady=(0, 10))
        tk.Label(form_body, text="Tipo de avaliação", bg="#f8f9fa", fg=COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).grid(row=1, column=0, sticky="w", padx=(0, 12), pady=(0, 4))
        tk.Label(form_body, text="Nota obtida (pontos)", bg="#f8f9fa", fg=COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).grid(row=1, column=1, sticky="w", padx=(0, 12), pady=(0, 4))
        legacy_types = tuple(
            item["Type"] for item in course.points
            if item["Type"] not in ASSESSMENT_TYPES
        )
        self.assessment_type = ttk.Combobox(
            form_body, state="readonly", values=ASSESSMENT_TYPES + legacy_types,
        )
        self.assessment_type.current(0)
        self.assessment_type.grid(row=2, column=0, sticky="ew", padx=(0, 12), ipady=5)
        self.assessment_points = tk.Entry(
            form_body, relief="flat", bg=COLORS["surface"], fg=COLORS["text"],
            font=("Segoe UI", 10), highlightthickness=1,
            highlightbackground=COLORS["border"], highlightcolor=COLORS["primary"],
        )
        self.assessment_points.grid(row=2, column=1, sticky="ew", padx=(0, 12), ipady=9)
        self.assessment_limit_label = tk.Label(
            form_body, text=f"Regista os pontos da avaliação; o acumulado da cadeira é {MAX_POINTS_PER_DISCIPLINE}.",
            bg="#f8f9fa", fg=COLORS["muted"], font=("Segoe UI", 8),
        )
        self.assessment_limit_label.grid(row=3, column=0, sticky="w", pady=(5, 0))
        form_body.grid_columnconfigure(0, weight=3)
        form_body.grid_columnconfigure(1, weight=1)
        action_row = tk.Frame(form_body, bg="#f8f9fa")
        action_row.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(11, 0))
        save_action = self._icon_action(
            action_row, "Guardar avaliação", "save", self._save_assessment,
            primary=True, padding=11,
        )
        save_action.pack(side="right")
        self.assessment_submit = save_action.text_widget
        self._icon_action(
            action_row, "Limpar", "clear", self._clear_assessment_form,
        ).pack(side="left", padx=8)
        self.assessment_delete_button = self._icon_action(
            action_row, "Remover selecionada", "delete", self._delete_assessment,
        )
        self.assessment_delete_button.pack(side="left")
        self.assessment_delete_button.set_enabled(False)

    def _field(self, parent, label, row, column, width=22, initial="", bg=None):
        bg = bg or COLORS["surface"]
        tk.Label(parent, text=label, bg=bg, fg=COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).grid(row=row, column=column, sticky="w",
                                                    padx=(0, 10), pady=(0, 4))
        entry = tk.Entry(parent, width=width, relief="flat", bg=COLORS["surface"],
                         fg=COLORS["text"], font=("Segoe UI", 10),
                         highlightthickness=1, highlightbackground=COLORS["border"],
                         highlightcolor=COLORS["primary"])
        entry.grid(row=row + 1, column=column, sticky="ew", padx=(0, 12), ipady=9)
        if initial:
            entry.insert(0, initial)
        return entry

    def _start_new_course(self):
        self.show_page("courses")
        self.course_search.delete(0, tk.END)
        self.course_search.insert(0, "Procurar cadeira")
        self.course_search.configure(fg=COLORS["muted"])
        self._refresh_course_list()
        self._show_course_form(editing=False)

    def _show_course_form(self, editing=None):
        for child in self.course_detail.winfo_children():
            child.destroy()
        if editing is None:
            editing = self.selected_course is not None
        course = self.manager.disciplines[self.selected_course] if editing else None
        tk.Label(self.course_detail, text="Editar cadeira" if editing else "Nova cadeira",
                 bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=24, pady=(24, 5))
        tk.Label(self.course_detail, text="Cada cadeira utiliza a mesma escala de pontos.",
                 bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 9)).pack(anchor="w", padx=24, pady=(0, 22))
        form = tk.Frame(self.course_detail, bg=COLORS["surface"])
        form.pack(fill="x", padx=24)
        form.grid_columnconfigure(0, weight=2)
        form.grid_columnconfigure(1, weight=1)
        self.course_name = self._field(form, "Nome da cadeira", 0, 0, initial=course.name if course else "")
        self.course_code = self._field(form, "Código (opcional)", 0, 1, initial=course.code if course else "")
        scale_card = tk.Frame(
            self.course_detail, bg=COLORS["soft"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        scale_card.pack(fill="x", padx=24, pady=(18, 0))
        self._icon(scale_card, "points", size=22, color=COLORS["primary"],
                   background=COLORS["soft"]).pack(side="left", padx=(14, 10), pady=12)
        tk.Label(
            scale_card, text=f"Escala desta cadeira: 0–{MAX_POINTS_PER_DISCIPLINE} pontos\n"
            "A nota provisória converte automaticamente esta escala para 0–20.",
            bg=COLORS["soft"], fg=COLORS["text"], justify="left",
            font=("Segoe UI", 9),
        ).pack(side="left", pady=10)
        actions = tk.Frame(self.course_detail, bg=COLORS["surface"])
        actions.pack(anchor="w", padx=24, pady=18)
        self._icon_action(
            actions, "Guardar cadeira", "save",
            lambda: self._save_course(editing), primary=True,
        ).pack(side="left")
        self._icon_action(
            actions, "Cancelar", "cancel", self._render_course_detail,
        ).pack(side="left", padx=9)

    def _save_course(self, editing):
        try:
            if editing:
                self.manager.update_discipline(
                    self.selected_course, self.course_name.get(),
                    MAX_POINTS_PER_DISCIPLINE, self.course_code.get(),
                )
            else:
                self.manager.add_discipline(
                    self.course_name.get(), MAX_POINTS_PER_DISCIPLINE, self.course_code.get(),
                )
                self.selected_course = len(self.manager.disciplines) - 1
        except ValueError as error:
            messagebox.showerror("Dados inválidos", str(error), parent=self.master)
            return
        if self._save_data():
            self._refresh_course_list()
            self._render_course_detail()
            self._draw_chart()

    def _delete_course(self):
        course = self.manager.disciplines[self.selected_course]
        if not messagebox.askyesno("Apagar cadeira", f"Apagar «{course.name}» e os seus registos?",
                                   parent=self.master):
            return
        self.manager.remove_discipline(self.selected_course)
        self.selected_course = min(self.selected_course, len(self.manager.disciplines) - 1) if self.manager.disciplines else None
        self._save_data()
        self._refresh_course_list()
        self._render_course_detail()
        self._draw_chart()

    def _load_assessment_form(self, _event=None):
        selection = self.assessment_table.selection()
        if not selection or self.selected_course is None:
            return
        index = int(selection[0])
        course = self.manager.disciplines[self.selected_course]
        assessment = course.points[index]
        self.assessment_edit_index = index
        self.assessment_type.set(assessment["Type"])
        self.assessment_points.delete(0, tk.END)
        self.assessment_points.insert(0, f'{assessment["points"]:g}')
        self.assessment_limit_label.configure(
            text=f"Edita os pontos da avaliação; o acumulado da cadeira é {MAX_POINTS_PER_DISCIPLINE}."
        )
        self.assessment_submit.configure(text="Guardar alterações")
        self.assessment_delete_button.set_enabled(True)

    def _clear_assessment_form(self):
        self.assessment_edit_index = None
        self.assessment_type.current(0)
        self.assessment_points.delete(0, tk.END)
        self.assessment_limit_label.configure(
            text=f"Regista os pontos da avaliação; o acumulado da cadeira é {MAX_POINTS_PER_DISCIPLINE}."
        )
        self.assessment_submit.configure(text="Guardar avaliação")
        self.assessment_delete_button.set_enabled(False)
        self.assessment_table.selection_remove(self.assessment_table.selection())

    def _save_assessment(self):
        if self.selected_course is None or not 0 <= self.selected_course < len(self.manager.disciplines):
            messagebox.showwarning("Seleciona uma cadeira", "Escolhe uma cadeira antes de guardar a nota.",
                                   parent=self.master)
            return
        course = self.manager.disciplines[self.selected_course]
        previous_points = list(course.points)
        try:
            assessment_type = self.assessment_type.get().strip()
            if assessment_type not in self.assessment_type.cget("values"):
                raise ValueError("Seleciona um tipo de avaliação da lista.")
            points = float(self.assessment_points.get())
            if self.assessment_edit_index is None:
                course.add_points(assessment_type, points)
            else:
                course.update_points(self.assessment_edit_index, assessment_type, points)
        except (ValueError, IndexError) as error:
            messagebox.showerror("Dados inválidos", str(error), parent=self.master)
            return
        if not self._save_data():
            course.points = previous_points
            return
        self._render_course_detail()
        self._draw_chart()

    def _delete_assessment(self):
        selection = self.assessment_table.selection()
        if not selection:
            messagebox.showwarning("Seleciona uma avaliação", "Escolhe uma avaliação da lista para apagar.",
                                   parent=self.master)
            return
        index = int(selection[0])
        course = self.manager.disciplines[self.selected_course]
        if not messagebox.askyesno("Apagar avaliação", "Queres apagar esta avaliação?",
                                   parent=self.master):
            return
        course.remove_points(index)
        self._save_data()
        self._render_course_detail()
        self._draw_chart()

    def _render_materials(self):
        toolbar = tk.Frame(self.content, bg=COLORS["background"])
        toolbar.pack(fill="x", pady=(0, 15))
        tk.Label(toolbar, text="Cada ficheiro fica associado à cadeira escolhida.",
                 bg=COLORS["background"], fg=COLORS["muted"],
                 font=("Segoe UI", 10)).pack(side="left")

        panel = tk.Frame(self.content, bg=COLORS["surface"],
                         highlightbackground=COLORS["border"], highlightthickness=1)
        panel.pack(fill="both", expand=True)
        controls = tk.Frame(panel, bg=COLORS["surface"])
        controls.pack(fill="x", padx=20, pady=18)
        tk.Label(controls, text="1. Escolhe uma cadeira", bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 10))
        names = [course.name for course in self.manager.disciplines]
        self.material_choice = ttk.Combobox(controls, state="readonly", values=names, width=35)
        self.material_choice.pack(side="left")
        if names:
            chosen = self.material_course if self.material_course is not None and self.material_course < len(names) else 0
            self.material_choice.current(chosen)
            self.material_course = chosen
        self.material_choice.bind("<<ComboboxSelected>>", self._select_material_course)
        self._icon_action(
            controls, "Carregar ficheiro", "upload", self._upload_material, primary=True,
        ).pack(side="right")

        tk.Label(panel, text="2. Os teus documentos", bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=(5, 10))
        table_wrap = tk.Frame(panel, bg=COLORS["surface"])
        table_wrap.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        self.material_table = ttk.Treeview(
            table_wrap,             columns=("name", "type"), show="headings", selectmode="browse",
        )
        self.material_table.heading("name", text="NOME DO FICHEIRO")
        self.material_table.heading("type", text="FORMATO")
        self.material_table.column("name", width=380, anchor="w")
        self.material_table.column("type", width=130, anchor="center")
        self.material_table.pack(fill="both", expand=True)
        self.material_table.bind("<Double-1>", lambda _event: self._open_material())
        self.material_empty = tk.Label(
            table_wrap,
            text="Escolhe uma cadeira e carrega o primeiro ficheiro.",
            bg=COLORS["surface"], fg=COLORS["muted"],
            font=("Segoe UI", 10),
        )
        self.material_empty.place(relx=0.5, rely=0.5, anchor="center")

        actions = tk.Frame(panel, bg=COLORS["surface"])
        actions.pack(fill="x", padx=20, pady=(0, 18))
        self._icon_action(
            actions, "Abrir selecionado", "open", self._open_material,
        ).pack(side="left")
        self._icon_action(
            actions, "Remover da lista", "delete", self._delete_material,
        ).pack(side="left", padx=8)
        self._refresh_materials()

    def _select_material_course(self, _event=None):
        self.material_course = self.material_choice.current()
        self._refresh_materials()

    def _refresh_materials(self):
        if not hasattr(self, "material_table") or not self.material_table.winfo_exists():
            return
        self.material_table.delete(*self.material_table.get_children())
        if self.material_course is None or not self.manager.disciplines:
            self.material_empty.configure(text="Cria uma cadeira antes de organizar os teus ficheiros.")
            self.material_empty.place(relx=0.5, rely=0.5, anchor="center")
            return
        course = self.manager.disciplines[self.material_course]
        for index, material in enumerate(course.materials):
            path = Path(material["path"])
            self.material_table.insert("", "end", iid=str(index),
                                       values=(material["name"], path.suffix[1:].upper() or "Ficheiro"))
        if course.materials:
            self.material_empty.place_forget()
        else:
            self.material_empty.configure(text="Ainda sem ficheiros. Usa «Carregar ficheiro» para começar.")
            self.material_empty.place(relx=0.5, rely=0.5, anchor="center")

    def _upload_material(self):
        if not self.manager.disciplines:
            messagebox.showwarning("Sem cadeiras", "Cria uma cadeira antes de carregar materiais.",
                                   parent=self.master)
            return
        if self.material_course is None:
            self.material_course = 0
        selected = filedialog.askopenfilenames(
            parent=self.master, title="Selecionar fichas ou documentos",
            filetypes=(("Todos os ficheiros", "*.*"),),
        )
        if not selected:
            return
        course = self.manager.disciplines[self.material_course]
        copied_paths = []
        new_materials = []
        try:
            MATERIALS_DIR.mkdir(parents=True, exist_ok=True)
            for source_name in selected:
                source = Path(source_name)
                destination = MATERIALS_DIR / f"{uuid.uuid4().hex[:10]}_{source.name}"
                shutil.copy2(source, destination)
                copied_paths.append(destination)
                new_materials.append({
                    "name": source.name,
                    "path": str(destination.relative_to(APP_DATA_DIR)),
                })
        except OSError as error:
            for copied_path in copied_paths:
                copied_path.unlink(missing_ok=True)
            messagebox.showerror("Erro ao carregar ficheiro", str(error), parent=self.master)
            return
        course.materials.extend(new_materials)
        if self._save_data():
            self._refresh_materials()

    def _open_material(self):
        selection = self.material_table.selection()
        if not selection:
            messagebox.showwarning("Seleciona um ficheiro", "Escolhe um documento para abrir.",
                                   parent=self.master)
            return
        material = self.manager.disciplines[self.material_course].materials[int(selection[0])]
        path = Path(material["path"])
        if not path.is_absolute():
            path = APP_DATA_DIR / path
        if not path.is_file():
            messagebox.showerror("Ficheiro não encontrado", f"Não foi possível encontrar:\n{path}",
                                 parent=self.master)
            return
        try:
            if sys.platform == "win32":
                os.startfile(path)
            elif sys.platform == "darwin":
                import subprocess
                subprocess.Popen(["open", str(path)])
            else:
                import subprocess
                subprocess.Popen(["xdg-open", str(path)])
        except OSError as error:
            messagebox.showerror("Erro ao abrir ficheiro", str(error), parent=self.master)

    def _delete_material(self):
        selection = self.material_table.selection()
        if not selection:
            messagebox.showwarning("Seleciona um ficheiro", "Escolhe um documento para remover.",
                                   parent=self.master)
            return
        course = self.manager.disciplines[self.material_course]
        index = int(selection[0])
        material = course.materials[index]
        if not messagebox.askyesno("Remover ficheiro", f"Remover «{material['name']}» desta cadeira?",
                                   parent=self.master):
            return
        course.materials.pop(index)
        self._save_data()
        self._refresh_materials()


def main():
    root = tk.Tk()

    def open_application():
        for child in root.winfo_children():
            child.destroy()
        root.geometry("1320x840")
        root.minsize(1080, 720)
        root.discipline_app = DisciplineApp(root)

    root.auth_screen = AuthScreen(root, open_application)
    root.mainloop()


if __name__ == "__main__":
    main()
