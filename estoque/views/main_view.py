"""
Janela principal — sidebar premium com indicador ativo e barra de status.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from controllers.auth_controller import session
from views.theme import C, FONT, apply_global_styles, make_separator


class MainView(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("StockPro — Controle de Estoque")
        self.configure(bg=C["bg"])
        self.state("zoomed")
        self.minsize(1100, 640)

        self._current_frame = None
        self._nav_buttons = {}
        self._active_nav = None

        apply_global_styles(self)
        self._build_layout()
        self._start_clock()

    # ── Layout ───────────────────────────────────────────────────────────────
    def _build_layout(self):
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=0)  # status bar

        self._build_sidebar()
        self._build_content_area()
        self._build_statusbar()

    # ── Sidebar ──────────────────────────────────────────────────────────────
    def _build_sidebar(self):
        sidebar = tk.Frame(self, bg=C["bg_sidebar"], width=240)
        sidebar.grid(row=0, column=0, rowspan=2, sticky="ns")
        sidebar.grid_propagate(False)
        sidebar.columnconfigure(0, weight=1)
        sidebar.rowconfigure(3, weight=1)

        # Logo
        logo_area = tk.Frame(sidebar, bg=C["bg_sidebar"], pady=28, padx=20)
        logo_area.grid(row=0, column=0, sticky="ew")

        logo_inner = tk.Frame(logo_area, bg=C["bg_sidebar"])
        logo_inner.pack(anchor="w")

        icon_box = tk.Frame(logo_inner, bg=C["accent_glow"],
                             highlightthickness=1, highlightbackground=C["accent_dark"])
        icon_box.pack(side="left", padx=(0, 12))
        tk.Label(icon_box, text="◈", font=("Segoe UI", 18, "bold"),
                 bg=C["accent_glow"], fg=C["accent_light"],
                 padx=8, pady=6).pack()

        name_col = tk.Frame(logo_inner, bg=C["bg_sidebar"])
        name_col.pack(side="left")
        tk.Label(name_col, text="StockPro", font=("Segoe UI", 14, "bold"),
                 bg=C["bg_sidebar"], fg=C["text"]).pack(anchor="w")
        tk.Label(name_col, text="v2.0", font=FONT["small"],
                 bg=C["bg_sidebar"], fg=C["text_dim"]).pack(anchor="w")

        make_separator(sidebar).grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 4))

        # Seção de navegação
        nav_label = tk.Frame(sidebar, bg=C["bg_sidebar"])
        nav_label.grid(row=2, column=0, sticky="ew", padx=20, pady=(10, 4))
        tk.Label(nav_label, text="NAVEGAÇÃO", font=FONT["small_bold"],
                 bg=C["bg_sidebar"], fg=C["text_dim"]).pack(anchor="w")

        nav_frame = tk.Frame(sidebar, bg=C["bg_sidebar"], padx=12)
        nav_frame.grid(row=3, column=0, sticky="new")

        nav_items = [
            ("dashboard", "🏠", "Dashboard",    self._show_dashboard),
            ("products",  "📦", "Produtos",      self._show_products),
            ("movements", "🔄", "Movimentações", self._show_movements),
        ]
        if session.is_admin:
            nav_items.append(("users", "👥", "Usuários", self._show_users))

        self._nav_buttons = {}
        self._nav_indicators = {}

        for key, icon, label, command in nav_items:
            self._make_nav_item(nav_frame, key, icon, label, command)

        make_separator(sidebar).grid(row=4, column=0, sticky="ew", padx=20, pady=4)

        # Perfil do usuário no rodapé
        user_area = tk.Frame(sidebar, bg=C["bg_sidebar"], pady=16, padx=20)
        user_area.grid(row=5, column=0, sticky="sew")
        sidebar.rowconfigure(5, weight=0)

        # Avatar
        avatar_row = tk.Frame(user_area, bg=C["bg_sidebar"])
        avatar_row.pack(fill="x")

        avatar = tk.Frame(avatar_row, bg=C["accent_dark"],
                           width=38, height=38)
        avatar.pack(side="left", padx=(0, 12))
        avatar.pack_propagate(False)
        initial = (session.user["nome"] or "?")[0].upper()
        tk.Label(avatar, text=initial, font=("Segoe UI", 14, "bold"),
                 bg=C["accent_dark"], fg="white").place(relx=0.5, rely=0.5, anchor="center")

        info_col = tk.Frame(avatar_row, bg=C["bg_sidebar"])
        info_col.pack(side="left", fill="x", expand=True)
        tk.Label(info_col, text=session.user["nome"], font=FONT["body_bold"],
                 bg=C["bg_sidebar"], fg=C["text"]).pack(anchor="w")
        tag = "🔑 Admin" if session.is_admin else "👤 Comum"
        badge_color = C["accent_light"] if session.is_admin else C["text_sec"]
        tk.Label(info_col, text=tag, font=FONT["small"],
                 bg=C["bg_sidebar"], fg=badge_color).pack(anchor="w")

        # Botão logout
        logout_btn = tk.Frame(user_area, bg=C["bg_sidebar"])
        logout_btn.pack(fill="x", pady=(10, 0))

        btn = tk.Button(
            logout_btn, text="⏻  Sair da Conta", font=FONT["small_bold"],
            bg=C["bg_sidebar"], fg=C["text_dim"],
            activebackground=C["danger_bg"], activeforeground=C["danger"],
            relief="flat", bd=0, cursor="hand2", anchor="w",
            padx=4, pady=6, command=self._do_logout
        )
        btn.pack(fill="x")
        btn.bind("<Enter>", lambda e: btn.configure(bg=C["danger_bg"], fg=C["danger"]))
        btn.bind("<Leave>", lambda e: btn.configure(bg=C["bg_sidebar"], fg=C["text_dim"]))

    def _make_nav_item(self, parent, key, icon, label, command):
        """Cria um item de navegação com indicador lateral."""
        container = tk.Frame(parent, bg=C["bg_sidebar"])
        container.pack(fill="x", pady=2)

        # Indicador esquerdo (barra colorida quando ativo)
        indicator = tk.Frame(container, bg=C["bg_sidebar"], width=3)
        indicator.pack(side="left", fill="y")

        btn = tk.Button(
            container, text=f"  {icon}   {label}", font=FONT["body"],
            bg=C["bg_sidebar"], fg=C["text_sec"],
            activebackground=C["bg_active"], activeforeground=C["text"],
            relief="flat", bd=0, cursor="hand2",
            anchor="w", padx=10, pady=11,
            command=lambda k=key, cmd=command: self._nav_click(k, cmd)
        )
        btn.pack(side="left", fill="x", expand=True)

        btn.bind("<Enter>", lambda e, b=btn, k=key: (
            b.configure(bg=C["bg_hover"], fg=C["text"])
            if self._active_nav != k else None
        ))
        btn.bind("<Leave>", lambda e, b=btn, k=key: (
            b.configure(
                bg=C["bg_active"] if self._active_nav == k else C["bg_sidebar"],
                fg=C["text"] if self._active_nav == k else C["text_sec"]
            )
        ))

        self._nav_buttons[key] = btn
        self._nav_indicators[key] = indicator

    # ── Área de conteúdo ─────────────────────────────────────────────────────
    def _build_content_area(self):
        self.content_frame = tk.Frame(self, bg=C["bg"])
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.content_frame.columnconfigure(0, weight=1)
        self.content_frame.rowconfigure(0, weight=1)

    # ── Status Bar ───────────────────────────────────────────────────────────
    def _build_statusbar(self):
        bar = tk.Frame(self, bg=C["bg_sidebar"], height=28)
        bar.grid(row=1, column=1, sticky="ew")
        bar.grid_propagate(False)

        # Indicador de banco conectado
        tk.Label(bar, text="●  Banco de dados conectado", font=FONT["small"],
                 bg=C["bg_sidebar"], fg=C["success"]).pack(side="left", padx=16)

        # Usuário logado
        perfil = "Admin" if session.is_admin else "Comum"
        tk.Label(bar, text=f"Logado como: {session.user['login']}  [{perfil}]",
                 font=FONT["small"], bg=C["bg_sidebar"], fg=C["text_sec"]).pack(side="right", padx=16)

        # Relógio
        self.lbl_clock = tk.Label(bar, text="", font=FONT["small"],
                                   bg=C["bg_sidebar"], fg=C["text_dim"])
        self.lbl_clock.pack(side="right", padx=4)

    def _start_clock(self):
        def tick():
            now = datetime.now().strftime("%d/%m/%Y  %H:%M:%S")
            if hasattr(self, "lbl_clock"):
                self.lbl_clock.configure(text=now + "  |  ")
            self.after(1000, tick)
        tick()

    # ── Navegação ─────────────────────────────────────────────────────────────
    def _nav_click(self, key: str, command):
        self._active_nav = key
        for k, btn in self._nav_buttons.items():
            is_active = (k == key)
            btn.configure(
                bg=C["bg_active"] if is_active else C["bg_sidebar"],
                fg=C["text"] if is_active else C["text_sec"],
                font=FONT["body_bold"] if is_active else FONT["body"],
            )
            self._nav_indicators[k].configure(
                bg=C["nav_indicator"] if is_active else C["bg_sidebar"]
            )
        command()

    def _load_frame(self, FrameClass, **kwargs):
        if self._current_frame:
            self._current_frame.destroy()
        self._current_frame = FrameClass(self.content_frame, **kwargs)
        self._current_frame.grid(row=0, column=0, sticky="nsew")

    def _show_dashboard(self):
        from views.dashboard_view import DashboardView
        self._load_frame(DashboardView, show_movements=self._show_movements,
                          show_products=self._show_products)

    def _show_products(self):
        from views.products_view import ProductsView
        self._load_frame(ProductsView)

    def _show_movements(self):
        from views.movements_view import MovementsView
        self._load_frame(MovementsView)

    def _show_users(self):
        from views.users_view import UsersView
        self._load_frame(UsersView)

    def _do_logout(self):
        if messagebox.askyesno("Logout", "Deseja realmente sair?",
                                parent=self, icon="question"):
            session.logout()
            self.destroy()
            import main
            main.start_app()

    def show_default(self):
        self._nav_click("dashboard", self._show_dashboard)
