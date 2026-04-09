"""
Tela de Login — redesenhada com tema premium.
"""
import tkinter as tk
from tkinter import ttk
from controllers.auth_controller import session
from views.theme import C, FONT, make_input, make_button


class LoginView(tk.Toplevel):
    def __init__(self, master, on_success):
        super().__init__(master)
        self.on_success = on_success
        self.title("StockPro — Login")
        self.resizable(False, False)
        self.configure(bg=C["bg"])
        self._center_window(480, 600)
        self.grab_set()
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _center_window(self, w, h):
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _build_ui(self):
        # Coluna lateral esquerda com accent strip
        accent_bar = tk.Frame(self, bg=C["accent"], width=4)
        accent_bar.pack(side="left", fill="y")

        outer = tk.Frame(self, bg=C["bg"])
        outer.pack(fill="both", expand=True, padx=40, pady=40)

        # ── Logo e título ────────────────────────────────────────────────────
        logo_row = tk.Frame(outer, bg=C["bg"])
        logo_row.pack(anchor="w", pady=(10, 20))

        logo_box = tk.Frame(logo_row, bg=C["accent_glow"],
                             highlightthickness=1, highlightbackground=C["accent"])
        logo_box.pack(side="left", padx=(0, 14))
        tk.Label(logo_box, text="◈", font=("Segoe UI", 28, "bold"),
                 bg=C["accent_glow"], fg=C["accent_light"],
                 padx=12, pady=8).pack()

        title_col = tk.Frame(logo_row, bg=C["bg"])
        title_col.pack(side="left")
        tk.Label(title_col, text="StockPro", font=("Segoe UI", 22, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(anchor="w")
        tk.Label(title_col, text="Controle de Estoque",
                 font=FONT["small"], bg=C["bg"], fg=C["text_sec"]).pack(anchor="w")

        # Divisor
        tk.Frame(outer, bg=C["border"], height=1).pack(fill="x", pady=(0, 28))

        # Subtítulo do formulário
        tk.Label(outer, text="Acesse sua conta", font=FONT["h2"],
                 bg=C["bg"], fg=C["text"]).pack(anchor="w")
        tk.Label(outer, text="Informe suas credenciais para continuar",
                 font=FONT["body"], bg=C["bg"], fg=C["text_sec"]).pack(anchor="w", pady=(4, 24))

        # ── Card do formulário ───────────────────────────────────────────────
        card = tk.Frame(outer, bg=C["bg_card"],
                         highlightthickness=1, highlightbackground=C["border"])
        card.pack(fill="x")
        inner = tk.Frame(card, bg=C["bg_card"], padx=28, pady=28)
        inner.pack(fill="x")

        # Campo login
        tk.Label(inner, text="LOGIN", font=FONT["label"],
                 bg=C["bg_card"], fg=C["text_sec"]).pack(anchor="w")
        self._login_frame, self.entry_login = make_input(inner)
        self._login_frame.pack(fill="x", pady=(6, 16))

        # Campo senha
        fpass_row = tk.Frame(inner, bg=C["bg_card"])
        fpass_row.pack(fill="x")
        tk.Label(fpass_row, text="SENHA", font=FONT["label"],
                 bg=C["bg_card"], fg=C["text_sec"]).pack(side="left", anchor="w")

        self._show_pass = False
        btn_eye = tk.Label(fpass_row, text="👁", font=FONT["small"],
                            bg=C["bg_card"], fg=C["text_dim"], cursor="hand2")
        btn_eye.pack(side="right")
        btn_eye.bind("<Button-1>", lambda e: self._toggle_pass(btn_eye))

        self._pass_frame, self.entry_senha = make_input(inner, show="•")
        self._pass_frame.pack(fill="x", pady=(6, 24))

        # Mensagem de erro com ícone
        self.err_frame = tk.Frame(inner, bg=C["danger_bg"],
                                   highlightthickness=1, highlightbackground=C["danger"])
        self.lbl_erro = tk.Label(self.err_frame, text="", font=FONT["body"],
                                  bg=C["danger_bg"], fg=C["danger"],
                                  wraplength=360, padx=12, pady=8)
        self.lbl_erro.pack(fill="x")

        # Botão entrar
        btn_entrar = make_button(inner, text="ENTRAR  →", command=self._do_login,
                                  variant="primary", pady=12, font=("Segoe UI", 12, "bold"))
        btn_entrar.pack(fill="x")

        # Credenciais padrão
        hint = tk.Frame(outer, bg=C["bg"])
        hint.pack(fill="x", pady=(20, 0))
        tk.Label(hint, text="Credenciais padrão:", font=FONT["small"],
                 bg=C["bg"], fg=C["text_dim"]).pack(side="left")
        tk.Label(hint, text="  admin / admin123", font=FONT["small_bold"],
                 bg=C["bg"], fg=C["text_sec"]).pack(side="left")

        # ── Foco e atalhos ───────────────────────────────────────────────────
        self.entry_login.focus_set()
        self.bind("<Return>", lambda e: self._do_login())

    def _toggle_pass(self, btn):
        self._show_pass = not self._show_pass
        self.entry_senha.configure(show="" if self._show_pass else "•")
        btn.configure(fg=C["accent"] if self._show_pass else C["text_dim"])

    def _do_login(self):
        login = self.entry_login.get().strip()
        senha = self.entry_senha.get().strip()

        # Limpa erro anterior
        self.err_frame.pack_forget()

        ok, msg = session.login(login, senha)
        if ok:
            self.destroy()
            self.on_success()
        else:
            self.lbl_erro.configure(text=f"  ✕  {msg}")
            self.err_frame.pack(fill="x", pady=(0, 12))
            self._shake()

    def _shake(self):
        """Pequena animação de shake na janela em caso de erro."""
        x0 = self.winfo_x()
        y0 = self.winfo_y()
        for i, dx in enumerate([8, -8, 6, -6, 3, -3, 0]):
            self.after(i * 40, lambda offset=dx: self.geometry(
                f"+{x0+offset}+{y0}"))

    def _on_close(self):
        self.master.destroy()
