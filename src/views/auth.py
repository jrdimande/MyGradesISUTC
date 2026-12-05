import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from src.data.AuthStorage import AuthStorage
from src.app_paths import app_data_dir, resource_path


LOGO_FILE = resource_path("src", "assets", "isutc_logo.png")

COLORS = {
    "background": "#f6f7f8",
    "surface": "#ffffff",
    "text": "#263244",
    "muted": "#748093",
    "primary": "#4d79a8",
    "primary_dark": "#3e668f",
    "border": "#e5e9ee",
    "soft": "#e8eff6",
}


class AuthScreen:
    def __init__(self, master, on_authenticated):
        self.master = master
        self.on_authenticated = on_authenticated
        self.storage = AuthStorage(app_data_dir() / "mygrades.db")
        self.first_setup = not self.storage.has_user()
        self.username = self.storage.username()
        self.logo_image = tk.PhotoImage(file=str(LOGO_FILE))

        self.master.title("MyGrades | Acesso")
        self.master.geometry("500x650")
        self.master.minsize(440, 590)
        self.master.configure(bg=COLORS["background"])
        self._configure_styles()
        self._build()

    def _configure_styles(self):
        style = ttk.Style()
        style.configure(
            "AuthVisibility.TButton",
            background=COLORS["soft"],
            foreground=COLORS["primary_dark"],
            font=("Segoe UI", 9, "bold"),
            padding=(12, 7),
            borderwidth=0,
        )
        style.map(
            "AuthVisibility.TButton",
            background=[("active", COLORS["border"])],
            foreground=[("active", COLORS["primary_dark"])],
        )

    def _build(self):
        outer = tk.Frame(self.master, bg=COLORS["background"])
        outer.pack(fill="both", expand=True, padx=35, pady=22)

        tk.Label(
            outer, image=self.logo_image, bg=COLORS["background"],
        ).pack(pady=(8, 15))

        card = tk.Frame(
            outer, bg=COLORS["surface"],
            highlightbackground=COLORS["border"], highlightthickness=1,
        )
        card.pack(fill="x", pady=(0, 15))

        body = tk.Frame(card, bg=COLORS["surface"])
        body.pack(fill="both", padx=34, pady=30)

        heading = "Configurar a sua conta" if self.first_setup else "Bem-vindo de volta"
        subtitle = (
            "Crie o seu acesso pessoal para proteger os dados académicos."
            if self.first_setup else
            "Introduza a sua senha para continuar."
        )
        tk.Label(
            body, text=heading, bg=COLORS["surface"], fg=COLORS["text"],
            font=("Segoe UI", 19, "bold"),
        ).pack(anchor="w")
        tk.Label(
            body, text=subtitle, bg=COLORS["surface"], fg=COLORS["muted"],
            font=("Segoe UI", 9), wraplength=355, justify="left",
        ).pack(anchor="w", pady=(6, 24))

        if self.first_setup:
            self.name_entry = self._add_field(body, "Nome do utilizador")
            self.name_entry.focus_set()
        else:
            tk.Label(
                body, text="UTILIZADOR", bg=COLORS["surface"], fg=COLORS["muted"],
                font=("Segoe UI", 8, "bold"),
            ).pack(anchor="w", pady=(0, 7))
            user_row = tk.Frame(body, bg=COLORS["soft"])
            user_row.pack(fill="x", pady=(0, 18))
            tk.Label(
                user_row, text=self.username or "", bg=COLORS["soft"], fg=COLORS["text"],
                font=("Segoe UI", 10, "bold"),
            ).pack(anchor="w", padx=12, pady=11)

        self.password_entry = self._add_field(body, "Senha", show="•")
        if self.first_setup:
            self.confirm_entry = self._add_field(
                body, "Confirmar senha", show="•", top_padding=16,
            )
        else:
            self.confirm_entry = None

        self.show_password = tk.BooleanVar(value=False)
        self.visibility_button = ttk.Button(
            body, text="Mostrar senha", style="AuthVisibility.TButton",
            command=self._toggle_password_visibility,
        )
        self.visibility_button.pack(anchor="w", pady=(10, 0))

        action_label = "Criar conta e continuar" if self.first_setup else "Entrar"
        tk.Button(
            body, text=action_label, command=self._submit,
            bg=COLORS["primary"], fg="#ffffff",
            activebackground=COLORS["primary_dark"], activeforeground="#ffffff",
            disabledforeground="#ffffff", font=("Segoe UI", 10, "bold"),
            relief="flat", borderwidth=0, width=30, padx=10, pady=10,
            cursor="hand2", highlightthickness=0,
        ).pack(anchor="center", pady=(22, 0))

        tk.Label(
            outer, text="Os seus dados ficam guardados neste dispositivo.",
            bg=COLORS["background"], fg=COLORS["muted"],
            font=("Segoe UI", 8),
        ).pack()

        self.master.bind("<Return>", lambda _event: self._submit())
        if not self.first_setup:
            self.password_entry.focus_set()

    def _add_field(self, parent, label, show="", top_padding=0):
        tk.Label(
            parent, text=label.upper(), bg=COLORS["surface"], fg=COLORS["muted"],
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(top_padding, 7))
        entry = tk.Entry(
            parent, show=show, relief="flat", bg=COLORS["surface"],
            fg=COLORS["text"], insertbackground=COLORS["text"],
            font=("Segoe UI", 11), highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["primary"],
        )
        entry.pack(fill="x", ipady=10)
        return entry

    def _toggle_password_visibility(self):
        visible = not self.show_password.get()
        self.show_password.set(visible)
        mask = "" if visible else "•"
        self.password_entry.configure(show=mask)
        if self.confirm_entry is not None:
            self.confirm_entry.configure(show=mask)
        self.visibility_button.configure(
            text="Ocultar senha" if visible else "Mostrar senha",
        )

    def _submit(self):
        password = self.password_entry.get()
        if not password:
            messagebox.showwarning(
                "Senha obrigatória", "Introduza uma senha para continuar.",
                parent=self.master,
            )
            self.password_entry.focus_set()
            return
        if self.first_setup:
            username = self.name_entry.get().strip()
            if not username:
                messagebox.showwarning(
                    "Nome obrigatório", "Introduza o nome do utilizador.",
                    parent=self.master,
                )
                self.name_entry.focus_set()
                return
            if password != self.confirm_entry.get():
                messagebox.showwarning(
                    "Senhas diferentes", "As senhas introduzidas não coincidem.",
                    parent=self.master,
                )
                self.confirm_entry.focus_set()
                return
            try:
                self.storage.create_user(username, password)
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror("Não foi possível criar a conta", str(error),
                                     parent=self.master)
                return
        else:
            try:
                valid = self.storage.verify_password(password)
            except sqlite3.Error as error:
                messagebox.showerror("Erro ao verificar a senha", str(error),
                                     parent=self.master)
                return
            if not valid:
                self.password_entry.delete(0, tk.END)
                messagebox.showerror(
                    "Senha incorreta", "A senha não está correta. Tente novamente.",
                    parent=self.master,
                )
                self.password_entry.focus_set()
                return

        self.master.unbind("<Return>")
        self.on_authenticated()
