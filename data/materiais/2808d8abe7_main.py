import os
import shutil
import sys
import uuid
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from src.controllers.DisciplineManager import DisciplineManager
from src.data.StorageJSON import StorageJSON
from src.models.Discipline import Discipline


APP_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = APP_ROOT / "dados.json"
MATERIALS_DIR = APP_ROOT / "data" / "materiais"

COLORS = {
    "background": "#f4f6fb",
    "surface": "#ffffff",
    "sidebar": "#111827",
    "sidebar_muted": "#9ca3af",
    "text": "#172033",
    "muted": "#748096",
    "primary": "#4f46e5",
    "primary_dark": "#4338ca",
    "border": "#e5e9f2",
    "green": "#0f9f6e",
    "red": "#dc4c64",
    "soft": "#eef0ff",
}


class DisciplineApp:
    def __init__(self, master):
        self.master = master
        self.master.title("MyGrades | Gestor académico")
        self.master.geometry("1240x800")
        self.master.minsize(1000, 680)
        self.master.configure(bg=COLORS["background"])

        self.manager = DisciplineManager()
        self.page = "dashboard"
        self.selected_course = None
        self.assessment_edit_index = None
        self.material_course = None
        self.nav_buttons = {}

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
            rowheight=36,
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
            padding=(14, 10),
            borderwidth=0,
        )
        style.map("Primary.TButton", background=[("active", COLORS["primary_dark"])])
        style.configure(
            "Secondary.TButton",
            background=COLORS["surface"],
            foreground=COLORS["text"],
            font=("Segoe UI", 9, "bold"),
            padding=(11, 8),
            borderwidth=1,
        )
        style.map("Secondary.TButton", background=[("active", COLORS["soft"])])

    def _build_shell(self):
        self.sidebar = tk.Frame(self.master, bg=COLORS["sidebar"], width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=COLORS["sidebar"])
        brand.pack(fill="x", padx=23, pady=(27, 38))
        tk.Label(brand, text="MG", bg=COLORS["primary"], fg="white",
                 font=("Segoe UI", 15, "bold"), width=3, height=1).pack(side="left")
        brand_text = tk.Frame(brand, bg=COLORS["sidebar"])
        brand_text.pack(side="left", padx=11)
        tk.Label(brand_text, text="MyGrades", bg=COLORS["sidebar"], fg="white",
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(brand_text, text="GESTOR ACADÉMICO", bg=COLORS["sidebar"],
                 fg=COLORS["sidebar_muted"], font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(2, 0))

        tk.Label(self.sidebar, text="ESPAÇO DE TRABALHO", bg=COLORS["sidebar"],
                 fg="#647084", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=25, pady=(0, 11))
        for key, label in (
            ("dashboard", "Visão geral"),
            ("courses", "Minhas cadeiras"),
            ("materials", "Fichas e materiais"),
        ):
            button = tk.Button(
                self.sidebar, text="   " + label, anchor="w", relief="flat",
                bd=0, cursor="hand2", font=("Segoe UI", 10, "bold"),
                padx=16, pady=12, command=lambda page=key: self.show_page(page),
            )
            button.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[key] = button

        footer = tk.Frame(self.sidebar, bg="#1c2535")
        footer.pack(side="bottom", fill="x", padx=14, pady=18)
        tk.Label(footer, text="Os teus dados ficam no teu dispositivo.",
                 bg="#1c2535", fg=COLORS["sidebar_muted"],
                 font=("Segoe UI", 8), wraplength=175, justify="left").pack(
                     anchor="w", padx=12, pady=12)

        self.main_area = tk.Frame(self.master, bg=COLORS["background"])
        self.main_area.pack(side="left", fill="both", expand=True)

        header = tk.Frame(self.main_area, bg=COLORS["surface"], height=72)
        header.pack(fill="x")
        header.pack_propagate(False)
        self.page_heading = tk.Label(header, text="", bg=COLORS["surface"],
                                     fg=COLORS["text"], font=("Segoe UI", 17, "bold"))
        self.page_heading.pack(side="left", padx=30)
        self.status_label = tk.Label(header, text="Dados locais", bg=COLORS["surface"],
                                     fg=COLORS["muted"], font=("Segoe UI", 9))
        self.status_label.pack(side="right", padx=(8, 24))
        ttk.Button(header, text="Guardar", style="Secondary.TButton",
                   command=self._save_data).pack(side="right", pady=14)

        self.content = tk.Frame(self.main_area, bg=COLORS["background"])
        self.content.pack(fill="both", expand=True, padx=28, pady=24)

    def _load_data(self):
        try:
            for item in StorageJSON.load_data(DATA_FILE):
                discipline = Discipline(
                    item["name"],
                    item["max_points"],
                    item.get("code", ""),
                    item.get("assessments", []),
                    item.get("materials", []),
                )
                self.manager.disciplines.append(discipline)
        except (OSError, ValueError, KeyError, TypeError) as error:
            messagebox.showerror("Erro ao carregar dados", str(error), parent=self.master)

    def _save_data(self):
        try:
            StorageJSON.save_data(DATA_FILE, self.manager.disciplines)
        except (OSError, TypeError, ValueError) as error:
            messagebox.showerror("Erro ao guardar", str(error), parent=self.master)
            return False
        self.status_label.configure(text="Guardado neste dispositivo")
        return True

    def _close(self):
        if self._save_data():
            self.master.destroy()

    def show_page(self, page):
        self.page = page
        for key, button in self.nav_buttons.items():
            active = key == page
            button.configure(
                bg="#303b55" if active else COLORS["sidebar"],
                fg="white" if active else COLORS["sidebar_muted"],
                activebackground="#303b55",
                activeforeground="white",
            )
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

    def _card(self, parent, title, value, note, accent=COLORS["primary"]):
        card = tk.Frame(parent, bg=COLORS["surface"], highlightbackground=COLORS["border"],
                        highlightthickness=1)
        tk.Frame(card, bg=accent, height=3).pack(fill="x")
        body = tk.Frame(card, bg=COLORS["surface"])
        body.pack(fill="both", expand=True, padx=18, pady=15)
        tk.Label(body, text=title.upper(), bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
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

        tk.Label(self.content, text="Olá! Aqui está o teu progresso académico.",
                 bg=COLORS["background"], fg=COLORS["muted"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 17))
        cards = tk.Frame(self.content, bg=COLORS["background"])
        cards.pack(fill="x")
        for column, args in enumerate((
            ("Cadeiras", str(len(courses)), "No teu semestre", COLORS["primary"]),
            ("Média provisória", f"{average:.1f}/20", "Média das cadeiras registadas", COLORS["green"]),
            ("Avaliações", str(assessments), "Notas lançadas", "#ed9b27"),
            ("Materiais", str(materials), "Fichas e documentos", "#cf5f91"),
        )):
            card = self._card(cards, *args)
            card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 10, 0))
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
        ttk.Button(quick, text="＋  Adicionar cadeira", style="Primary.TButton",
                   command=lambda: self.show_page("courses")).pack(fill="x", padx=17, pady=5)
        ttk.Button(quick, text="Ver fichas e materiais", style="Secondary.TButton",
                   command=lambda: self.show_page("materials")).pack(fill="x", padx=17, pady=5)
        tk.Label(quick, text="Dica", bg=COLORS["surface"], fg=COLORS["primary"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18, pady=(26, 5))
        tk.Label(quick, text="Regista cada avaliação para acompanhar a tua média e os pontos que faltam.",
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
        tk.Label(toolbar, text="Organiza as cadeiras e acompanha cada avaliação.",
                 bg=COLORS["background"], fg=COLORS["muted"],
                 font=("Segoe UI", 10)).pack(side="left")
        ttk.Button(toolbar, text="＋  Nova cadeira", style="Primary.TButton",
                   command=self._show_course_form).pack(side="right")

        layout = tk.Frame(self.content, bg=COLORS["background"])
        layout.pack(fill="both", expand=True)
        left = tk.Frame(layout, bg=COLORS["surface"], width=285,
                        highlightbackground=COLORS["border"], highlightthickness=1)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        tk.Label(left, text="AS TUAS CADEIRAS", bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=17, pady=(17, 10))
        self.course_list = tk.Listbox(
            left, bg=COLORS["surface"], fg=COLORS["text"], selectbackground=COLORS["soft"],
            selectforeground=COLORS["primary_dark"], activestyle="none", bd=0,
            highlightthickness=0, font=("Segoe UI", 10), exportselection=False,
        )
        self.course_list.pack(fill="both", expand=True, padx=9, pady=(0, 10))
        self.course_list.bind("<<ListboxSelect>>", self._select_course)
        self._refresh_course_list()

        self.course_detail = tk.Frame(layout, bg=COLORS["surface"],
                                      highlightbackground=COLORS["border"], highlightthickness=1)
        self.course_detail.pack(side="left", fill="both", expand=True, padx=(15, 0))
        self._render_course_detail()

    def _refresh_course_list(self):
        self.course_list.delete(0, tk.END)
        for course in self.manager.disciplines:
            code = f"  ·  {course.code}" if course.code else ""
            self.course_list.insert(tk.END, f"{course.name}{code}")
        if self.selected_course is not None and self.selected_course < len(self.manager.disciplines):
            self.course_list.selection_set(self.selected_course)

    def _select_course(self, _event=None):
        selection = self.course_list.curselection()
        if not selection:
            return
        self.selected_course = selection[0]
        self.assessment_edit_index = None
        self._render_course_detail()

    def _render_course_detail(self):
        for child in self.course_detail.winfo_children():
            child.destroy()
        if self.selected_course is None or self.selected_course >= len(self.manager.disciplines):
            self.selected_course = None
            tk.Label(self.course_detail, text="Ainda não tens cadeiras.",
                     bg=COLORS["surface"], fg=COLORS["muted"],
                     font=("Segoe UI", 12)).pack(expand=True)
            tk.Label(self.course_detail, text="Cria uma cadeira para começar a registar o teu progresso.",
                     bg=COLORS["surface"], fg=COLORS["muted"],
                     font=("Segoe UI", 9)).pack(pady=(0, 25))
            return

        course = self.manager.disciplines[self.selected_course]
        header = tk.Frame(self.course_detail, bg=COLORS["surface"])
        header.pack(fill="x", padx=20, pady=(17, 10))
        title_area = tk.Frame(header, bg=COLORS["surface"])
        title_area.pack(side="left", fill="x", expand=True)
        tk.Label(title_area, text=course.name, bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 16, "bold")).pack(anchor="w")
        tk.Label(title_area, text=f"{course.code or 'Sem código'}  ·  Máximo {course.max_points:g} pontos",
                 bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))
        ttk.Button(header, text="Editar", style="Secondary.TButton",
                   command=self._show_course_form).pack(side="right", padx=(7, 0))
        ttk.Button(header, text="Apagar", style="Secondary.TButton",
                   command=self._delete_course).pack(side="right")

        stats = tk.Frame(self.course_detail, bg=COLORS["background"])
        stats.pack(fill="x", padx=20, pady=(5, 13))
        values = (
            ("MÉDIA PROVISÓRIA", f"{course.calculate_provisional_pts()}/20"),
            ("PONTOS OBTIDOS", f"{course.accumulated_pts:g}"),
            ("PARA CHEGAR A 10", f"{course.calculate_min_missing_pts():g} pts"),
        )
        for index, (label, value) in enumerate(values):
            item = tk.Frame(stats, bg=COLORS["background"])
            item.grid(row=0, column=index, sticky="ew", padx=(0, 8))
            stats.grid_columnconfigure(index, weight=1)
            tk.Label(item, text=label, bg=COLORS["background"], fg=COLORS["muted"],
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=10, pady=(8, 1))
            tk.Label(item, text=value, bg=COLORS["background"], fg=COLORS["text"],
                     font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=10, pady=(0, 8))

        tk.Label(self.course_detail, text="Avaliações", bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(4, 8))
        table_frame = tk.Frame(self.course_detail, bg=COLORS["surface"])
        table_frame.pack(fill="both", expand=True, padx=20)
        self.assessment_table = ttk.Treeview(
            table_frame, columns=("type", "points"), show="headings", selectmode="browse",
            height=5,
        )
        self.assessment_table.heading("type", text="AVALIAÇÃO")
        self.assessment_table.heading("points", text="PONTOS")
        self.assessment_table.column("type", anchor="w", width=250)
        self.assessment_table.column("points", anchor="center", width=100)
        self.assessment_table.pack(fill="both", expand=True)
        for index, assessment in enumerate(course.points):
            self.assessment_table.insert(
                "", "end", iid=str(index),
                values=(assessment["Type"], f'{assessment["points"]:g}'),
            )
        self.assessment_table.bind("<<TreeviewSelect>>", self._load_assessment_form)

        form = tk.Frame(self.course_detail, bg=COLORS["background"])
        form.pack(fill="x", padx=20, pady=(12, 18))
        self.assessment_type = self._field(form, "Tipo de avaliação", 0, 0, width=23)
        self.assessment_points = self._field(form, "Pontos obtidos", 0, 2, width=12)
        self.assessment_submit = ttk.Button(form, text="Adicionar avaliação",
                                            style="Primary.TButton", command=self._save_assessment)
        self.assessment_submit.grid(row=2, column=0, sticky="w", pady=(9, 0))
        ttk.Button(form, text="Limpar", style="Secondary.TButton",
                   command=self._clear_assessment_form).grid(row=2, column=1, sticky="w", padx=(8, 0), pady=(9, 0))
        ttk.Button(form, text="Apagar avaliação", style="Secondary.TButton",
                   command=self._delete_assessment).grid(row=2, column=2, sticky="w", padx=(8, 0), pady=(9, 0))

    def _field(self, parent, label, row, column, width=22, initial=""):
        tk.Label(parent, text=label, bg=COLORS["background"], fg=COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).grid(row=row, column=column, sticky="w",
                                                    padx=(0, 10), pady=(0, 4))
        entry = tk.Entry(parent, width=width, relief="flat", bg=COLORS["surface"],
                         fg=COLORS["text"], font=("Segoe UI", 10),
                         highlightthickness=1, highlightbackground=COLORS["border"],
                         highlightcolor=COLORS["primary"])
        entry.grid(row=row + 1, column=column, sticky="ew", padx=(0, 12), ipady=8)
        if initial:
            entry.insert(0, initial)
        return entry

    def _show_course_form(self):
        for child in self.course_detail.winfo_children():
            child.destroy()
        editing = self.selected_course is not None
        course = self.manager.disciplines[self.selected_course] if editing else None
        tk.Label(self.course_detail, text="Editar cadeira" if editing else "Nova cadeira",
                 bg=COLORS["surface"], fg=COLORS["text"],
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=24, pady=(24, 5))
        tk.Label(self.course_detail, text="Identifica a cadeira e define a pontuação total do semestre.",
                 bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 9)).pack(anchor="w", padx=24, pady=(0, 22))
        form = tk.Frame(self.course_detail, bg=COLORS["surface"])
        form.pack(fill="x", padx=24)
        self.course_name = self._field(form, "Nome da cadeira", 0, 0, initial=course.name if course else "")
        self.course_code = self._field(form, "Código (opcional)", 0, 1, initial=course.code if course else "")
        self.course_max = self._field(
            form, "Pontos máximos", 2, 0, initial=f"{course.max_points:g}" if course else "20"
        )
        actions = tk.Frame(self.course_detail, bg=COLORS["surface"])
        actions.pack(anchor="w", padx=24, pady=18)
        ttk.Button(actions, text="Guardar cadeira", style="Primary.TButton",
                   command=lambda: self._save_course(editing)).pack(side="left")
        ttk.Button(actions, text="Cancelar", style="Secondary.TButton",
                   command=self._render_course_detail).pack(side="left", padx=9)

    def _save_course(self, editing):
        try:
            if editing:
                self.manager.update_discipline(
                    self.selected_course, self.course_name.get(),
                    self.course_max.get(), self.course_code.get(),
                )
            else:
                self.manager.add_discipline(
                    self.course_name.get(), self.course_max.get(), self.course_code.get(),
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
        self.assessment_type.delete(0, tk.END)
        self.assessment_type.insert(0, assessment["Type"])
        self.assessment_points.delete(0, tk.END)
        self.assessment_points.insert(0, f'{assessment["points"]:g}')
        self.assessment_submit.configure(text="Guardar alterações")

    def _clear_assessment_form(self):
        self.assessment_edit_index = None
        self.assessment_type.delete(0, tk.END)
        self.assessment_points.delete(0, tk.END)
        self.assessment_submit.configure(text="Adicionar avaliação")
        self.assessment_table.selection_remove(self.assessment_table.selection())

    def _save_assessment(self):
        course = self.manager.disciplines[self.selected_course]
        try:
            points = float(self.assessment_points.get())
            if self.assessment_edit_index is None:
                course.add_points(self.assessment_type.get(), points)
            else:
                course.update_points(self.assessment_edit_index, self.assessment_type.get(), points)
        except (ValueError, IndexError) as error:
            messagebox.showerror("Dados inválidos", str(error), parent=self.master)
            return
        self._save_data()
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
        tk.Label(toolbar, text="Guarda fichas, apontamentos e outros documentos junto de cada cadeira.",
                 bg=COLORS["background"], fg=COLORS["muted"],
                 font=("Segoe UI", 10)).pack(side="left")

        panel = tk.Frame(self.content, bg=COLORS["surface"],
                         highlightbackground=COLORS["border"], highlightthickness=1)
        panel.pack(fill="both", expand=True)
        controls = tk.Frame(panel, bg=COLORS["surface"])
        controls.pack(fill="x", padx=20, pady=18)
        tk.Label(controls, text="Cadeira", bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 8))
        names = [course.name for course in self.manager.disciplines]
        self.material_choice = ttk.Combobox(controls, state="readonly", values=names, width=35)
        self.material_choice.pack(side="left")
        if names:
            chosen = self.material_course if self.material_course is not None and self.material_course < len(names) else 0
            self.material_choice.current(chosen)
            self.material_course = chosen
        self.material_choice.bind("<<ComboboxSelected>>", self._select_material_course)
        ttk.Button(controls, text="＋  Carregar ficheiro", style="Primary.TButton",
                   command=self._upload_material).pack(side="right")

        tk.Label(panel, text="DOCUMENTOS DA CADEIRA", bg=COLORS["surface"], fg=COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=20, pady=(5, 8))
        table_wrap = tk.Frame(panel, bg=COLORS["surface"])
        table_wrap.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        self.material_table = ttk.Treeview(
            table_wrap, columns=("name", "path"), show="headings", selectmode="browse",
        )
        self.material_table.heading("name", text="FICHEIRO")
        self.material_table.heading("path", text="LOCALIZAÇÃO")
        self.material_table.column("name", width=280, anchor="w")
        self.material_table.column("path", width=380, anchor="w")
        self.material_table.pack(fill="both", expand=True)

        actions = tk.Frame(panel, bg=COLORS["surface"])
        actions.pack(fill="x", padx=20, pady=(0, 18))
        ttk.Button(actions, text="Abrir ficheiro", style="Secondary.TButton",
                   command=self._open_material).pack(side="left")
        ttk.Button(actions, text="Remover da lista", style="Secondary.TButton",
                   command=self._delete_material).pack(side="left", padx=8)
        self._refresh_materials()

    def _select_material_course(self, _event=None):
        self.material_course = self.material_choice.current()
        self._refresh_materials()

    def _refresh_materials(self):
        if not hasattr(self, "material_table") or not self.material_table.winfo_exists():
            return
        self.material_table.delete(*self.material_table.get_children())
        if self.material_course is None or not self.manager.disciplines:
            return
        course = self.manager.disciplines[self.material_course]
        for index, material in enumerate(course.materials):
            path = Path(material["path"])
            display_path = str(path if path.is_absolute() else APP_ROOT / path)
            self.material_table.insert("", "end", iid=str(index),
                                       values=(material["name"], display_path))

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
                    "path": str(destination.relative_to(APP_ROOT)),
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
            path = APP_ROOT / path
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


if __name__ == "__main__":
    root = tk.Tk()
    app = DisciplineApp(root)
    root.mainloop()
