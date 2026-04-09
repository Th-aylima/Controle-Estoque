"""
Tela de Usuários — gestão de usuários com design premium.
Restrita ao perfil Administrador.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from models.user import UserModel
from controllers.auth_controller import session
from views.theme import C, FONT, make_button, make_input, make_separator


class UsersView(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=C["bg"])
        self._selected_id = None
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        if not session.is_admin:
            self._build_access_denied()
            return

        self._build_ui()
        self._load_users()

    def _build_access_denied(self):
        center = tk.Frame(self, bg=C["bg"])
        center.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(center, text="⛔", font=("Segoe UI", 48),
                 bg=C["bg"], fg=C["danger"]).pack()
        tk.Label(center, text="Acesso Restrito", font=("Segoe UI", 20, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(pady=(8, 4))
        tk.Label(center, text="Apenas o Administrador pode gerenciar usuários.",
                 font=FONT["body"], bg=C["bg"], fg=C["text_sec"]).pack()

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg=C["bg"], pady=24, padx=36)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(1, weight=1)

        left = tk.Frame(header, bg=C["bg"])
        left.grid(row=0, column=0, sticky="w")
        tk.Label(left, text="Usuários", font=("Segoe UI", 22, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(anchor="w")
        tk.Label(left, text="Gerencie os acessos ao sistema",
                 font=FONT["body"], bg=C["bg"], fg=C["text_sec"]).pack(anchor="w")

        make_button(header, "＋  Novo Usuário", command=self._open_form_new,
                     variant="primary", padx=16, pady=9
                     ).grid(row=0, column=1, sticky="e")

        # Tabela
        table_outer = tk.Frame(self, bg=C["bg"], padx=36)
        table_outer.grid(row=1, column=0, sticky="nsew")
        table_outer.columnconfigure(0, weight=1)
        table_outer.rowconfigure(0, weight=1)

        tree_wrap = tk.Frame(table_outer, bg=C["border"])
        tree_wrap.grid(row=0, column=0, sticky="nsew")
        tree_wrap.columnconfigure(0, weight=1)
        tree_wrap.rowconfigure(0, weight=1)

        cols = ("nome", "login", "perfil", "ativo", "criado_em")
        self.tree = ttk.Treeview(tree_wrap, columns=cols, show="headings", selectmode="browse")
        col_conf = [
            ("nome",      "Nome Completo", 260, "w"),
            ("login",     "Login",         160, "center"),
            ("perfil",    "Perfil",        130, "center"),
            ("ativo",     "Status",        110, "center"),
            ("criado_em", "Criado em",     175, "center"),
        ]
        for cid, label, w, anch in col_conf:
            self.tree.heading(cid, text=label)
            self.tree.column(cid, width=w, minwidth=60, anchor=anch)

        vsb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        self.tree.tag_configure("admin",   foreground=C["accent_light"])
        self.tree.tag_configure("comum",   foreground=C["text"])
        self.tree.tag_configure("inativo", foreground=C["text_dim"])

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda e: self._open_form_edit())

        # Action bar
        bar = tk.Frame(self, bg=C["bg_card"],
                        highlightthickness=1, highlightbackground=C["border"],
                        padx=36, pady=12)
        bar.grid(row=2, column=0, sticky="ew")

        self.lbl_count = tk.Label(bar, text="", font=FONT["small"],
                                   bg=C["bg_card"], fg=C["text_sec"])
        self.lbl_count.pack(side="left")

        self.btn_inativar = make_button(
            bar, "🚫  Inativar", self._inativar, variant="danger",
            padx=14, pady=7
        )
        self.btn_inativar.pack(side="right", padx=(8, 0))
        self.btn_inativar.configure(state="disabled")

        self.btn_edit = make_button(
            bar, "✏  Editar", self._open_form_edit, variant="ghost",
            padx=14, pady=7
        )
        self.btn_edit.pack(side="right")
        self.btn_edit.configure(state="disabled")

    def _load_users(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        usuarios = UserModel.get_all()
        for u in usuarios:
            perfil_label = "🔑 Administrador" if u["perfil"] == "admin" else "👤 Comum"
            status = "✅ Ativo" if u["ativo"] else "🔴 Inativo"
            if not u["ativo"]:
                tag = "inativo"
            elif u["perfil"] == "admin":
                tag = "admin"
            else:
                tag = "comum"
            self.tree.insert("", "end", iid=str(u["id"]), tags=(tag,), values=(
                u["nome"], u["login"], perfil_label, status, u["criado_em"]
            ))
        self.lbl_count.configure(text=f"{len(usuarios)} usuário(s) cadastrado(s)")
        self._selected_id = None
        self._update_buttons()

    def _on_select(self, _e=None):
        sel = self.tree.selection()
        self._selected_id = int(sel[0]) if sel else None
        self._update_buttons()

    def _update_buttons(self):
        state = "normal" if self._selected_id else "disabled"
        self.btn_edit.configure(state=state)
        self.btn_inativar.configure(
            state=state if (self._selected_id and self._selected_id != session.user["id"]) else "disabled"
        )

    def _open_form_new(self):
        UserForm(self, title="Novo Usuário", usuario=None, on_save=self._load_users)

    def _open_form_edit(self):
        if not self._selected_id:
            return
        all_users = {u["id"]: u for u in UserModel.get_all()}
        u = all_users.get(self._selected_id)
        if u:
            UserForm(self, title="Editar Usuário", usuario=u, on_save=self._load_users)

    def _inativar(self):
        if not self._selected_id or self._selected_id == session.user["id"]:
            return
        if messagebox.askyesno("Confirmar", "Deseja inativar este usuário?",
                                icon="warning", parent=self):
            UserModel.delete(self._selected_id)
            self._load_users()


# ── Formulário modal ─────────────────────────────────────────────────────────
class UserForm(tk.Toplevel):
    PERFIS  = ["admin", "comum"]
    STATUS  = ["Ativo", "Inativo"]

    def __init__(self, master, title, usuario, on_save):
        super().__init__(master)
        self.usuario = usuario
        self.on_save = on_save
        self.title(f"StockPro — {title}")
        self.configure(bg=C["bg"])
        self.resizable(False, False)
        w, h = 500, 520
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.grab_set()
        self._build()
        if usuario:
            self._fill(usuario)

    def _build(self):
        # Título
        bar = tk.Frame(self, bg=C["accent_dark"], pady=12, padx=24)
        bar.pack(fill="x")
        tk.Label(bar, text=f"{'Editar' if self.usuario else 'Novo'} Usuário",
                 font=FONT["h2"], bg=C["accent_dark"], fg="white").pack(side="left")
        tk.Button(bar, text="✕", font=FONT["body_bold"],
                  bg=C["accent_dark"], fg="white",
                  activebackground=C["danger"], activeforeground="white",
                  relief="flat", bd=0, cursor="hand2",
                  command=self.destroy).pack(side="right")

        outer = tk.Frame(self, bg=C["bg"], padx=28, pady=20)
        outer.pack(fill="both", expand=True)

        card = tk.Frame(outer, bg=C["bg_card"],
                         highlightthickness=1, highlightbackground=C["border"])
        card.pack(fill="x")
        inner = tk.Frame(card, bg=C["bg_card"], padx=24, pady=24)
        inner.pack(fill="x")
        inner.columnconfigure(1, weight=1)

        campos = [
            ("nome",   "Nome Completo *", "entry"),
            ("login",  "Login *",          "entry"),
            ("perfil", "Perfil *",          "combo", self.PERFIS),
            ("ativo",  "Status",            "combo", self.STATUS),
            ("senha",  ("Senha" if not self.usuario else "Nova Senha (opcional)"), "pass"),
        ]

        self.fields = {}
        for i, item in enumerate(campos):
            key, label = item[0], item[1]
            tipo  = item[2] if len(item) > 2 else "entry"
            opts  = item[3] if len(item) > 3 else None

            tk.Label(inner, text=label, font=FONT["label"],
                     bg=C["bg_card"], fg=C["text_sec"]).grid(
                row=i, column=0, sticky="w", pady=8, padx=(0, 16))

            if tipo == "combo":
                var = tk.StringVar()
                w = ttk.Combobox(inner, textvariable=var, values=opts,
                                  state="readonly", font=FONT["body"])
                w.var = var
                w.grid(row=i, column=1, sticky="ew", pady=8)
                self.fields[key] = w
            else:
                show = "•" if tipo == "pass" else ""
                frame, entry = make_input(inner, show=show)
                frame.grid(row=i, column=1, sticky="ew", pady=8)
                self.fields[key] = entry

        self.lbl_erro = tk.Label(outer, text="", font=FONT["body"],
                                   bg=C["bg"], fg=C["danger"], wraplength=420)
        self.lbl_erro.pack(pady=(12, 0))

        btn_row = tk.Frame(outer, bg=C["bg"])
        btn_row.pack(fill="x", pady=(10, 0))
        make_button(btn_row, "Cancelar", self.destroy, variant="ghost",
                     padx=16, pady=9).pack(side="left")
        make_button(btn_row, "💾  Salvar", self._save, variant="primary",
                     padx=20, pady=9).pack(side="right")

    def _get(self, key):
        w = self.fields[key]
        if isinstance(w, ttk.Combobox):
            return w.get()
        return w.get().strip()

    def _set(self, key, val):
        w = self.fields[key]
        if isinstance(w, ttk.Combobox):
            w.set(str(val))
        else:
            w.delete(0, "end")
            w.insert(0, str(val))

    def _fill(self, u):
        self._set("nome",   u["nome"])
        self._set("login",  u["login"])
        self._set("perfil", u["perfil"])
        self._set("ativo",  "Ativo" if u["ativo"] else "Inativo")

    def _save(self):
        dados = {k: self._get(k) for k in self.fields}

        if not dados["nome"]:
            self.lbl_erro.configure(text="⚠  Nome obrigatório.")
            return
        if not dados["login"]:
            self.lbl_erro.configure(text="⚠  Login obrigatório.")
            return
        if not dados["perfil"]:
            self.lbl_erro.configure(text="⚠  Selecione o perfil.")
            return
        if not self.usuario and not dados["senha"]:
            self.lbl_erro.configure(text="⚠  Senha obrigatória para novo usuário.")
            return

        if self.usuario:
            if UserModel.login_exists(dados["login"], self.usuario["id"]):
                self.lbl_erro.configure(text="⚠  Login já está em uso.")
                return
            ativo = 1 if dados["ativo"] == "Ativo" else 0
            UserModel.update(self.usuario["id"], dados["nome"], dados["perfil"],
                              ativo, dados["senha"] or None)
            messagebox.showinfo("Sucesso", "Usuário atualizado com sucesso!", parent=self)
        else:
            if UserModel.login_exists(dados["login"]):
                self.lbl_erro.configure(text="⚠  Login já está em uso.")
                return
            ok = UserModel.create(dados["nome"], dados["login"], dados["senha"], dados["perfil"])
            if not ok:
                self.lbl_erro.configure(text="⚠  Erro ao criar usuário.")
                return
            messagebox.showinfo("Sucesso", "Usuário criado com sucesso!", parent=self)

        self.on_save()
        self.destroy()
