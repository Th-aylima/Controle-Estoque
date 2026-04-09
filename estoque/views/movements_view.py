"""
Tela de Movimentações — painel split redesenhado.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from controllers.stock_controller import StockController
from controllers.auth_controller import session
from views.theme import C, FONT, make_button, make_separator


class MovementsView(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=C["bg"])
        self._produto_atual = None
        self._produtos_lista = []
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._build_ui()
        self._load_history()

    def _build_ui(self):
        self._build_form_panel()
        self._build_history_panel()

    # ── Painel Esquerdo: Formulário ──────────────────────────────────────────
    def _build_form_panel(self):
        panel = tk.Frame(self, bg=C["bg_card"], width=380,
                          highlightthickness=1, highlightbackground=C["border"])
        panel.grid(row=0, column=0, sticky="ns")
        panel.grid_propagate(False)
        panel.columnconfigure(0, weight=1)

        # Título do painel
        title_bar = tk.Frame(panel, bg=C["accent_dark"], pady=14, padx=24)
        title_bar.pack(fill="x")
        tk.Label(title_bar, text="Registrar Movimentação",
                 font=FONT["h3"], bg=C["accent_dark"], fg="white").pack(anchor="w")
        tk.Label(title_bar, text="Entrada ou saída de estoque",
                 font=FONT["small"], bg=C["accent_dark"], fg="#B0BCFF").pack(anchor="w")

        body = tk.Frame(panel, bg=C["bg_card"], padx=24, pady=22)
        body.pack(fill="both", expand=True)

        # ── Tipo ─────────────────────────────────────────────────────────────
        tk.Label(body, text="TIPO DE OPERAÇÃO", font=FONT["label"],
                 bg=C["bg_card"], fg=C["text_sec"]).pack(anchor="w")

        self.tipo_var = tk.StringVar(value="entrada")
        tipo_row = tk.Frame(body, bg=C["bg_card"])
        tipo_row.pack(fill="x", pady=(8, 18))
        tipo_row.columnconfigure(0, weight=1)
        tipo_row.columnconfigure(1, weight=1)

        self.btn_t_entrada = self._radio_toggle(
            tipo_row, "📥  Entrada", "entrada", C["success"], C["success_bg"], col=0
        )
        self.btn_t_saida = self._radio_toggle(
            tipo_row, "📤  Saída", "saida", C["danger"], C["danger_bg"], col=1
        )
        self._update_tipo()

        # ── Produto ──────────────────────────────────────────────────────────
        tk.Label(body, text="PRODUTO *", font=FONT["label"],
                 bg=C["bg_card"], fg=C["text_sec"]).pack(anchor="w")

        search_wrap = tk.Frame(body, bg=C["bg_input"],
                                highlightthickness=1, highlightbackground=C["border"],
                                highlightcolor=C["accent"])
        search_wrap.pack(fill="x", pady=(6, 4))
        tk.Label(search_wrap, text="🔍", font=FONT["body"],
                 bg=C["bg_input"], fg=C["text_dim"], padx=8).pack(side="left")
        self.prod_search = tk.Entry(
            search_wrap, font=FONT["body"], bg=C["bg_input"], fg=C["text"],
            insertbackground=C["accent"], relief="flat", bd=6
        )
        self.prod_search.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.prod_search.bind("<KeyRelease>", self._search)
        self.prod_search.bind("<FocusIn>",  lambda e: search_wrap.configure(highlightbackground=C["accent"]))
        self.prod_search.bind("<FocusOut>", lambda e: search_wrap.configure(highlightbackground=C["border"]))

        # Dropdown de resultados
        self.lb_frame = tk.Frame(body, bg=C["bg"],
                                  highlightthickness=1, highlightbackground=C["border"])
        self.listbox = tk.Listbox(
            self.lb_frame, font=FONT["body"], bg=C["bg"], fg=C["text"],
            selectbackground=C["accent"], selectforeground="white",
            relief="flat", bd=0, height=5, activestyle="none"
        )
        self.listbox.pack(fill="both")
        self.listbox.bind("<<ListboxSelect>>", self._select_produto)

        # Card do produto selecionado
        self.prod_card = tk.Frame(body, bg=C["bg_active"],
                                   highlightthickness=1, highlightbackground=C["accent_dark"])
        pci = tk.Frame(self.prod_card, bg=C["bg_active"], padx=14, pady=12)
        pci.pack(fill="x")
        self.lbl_prod_nome  = tk.Label(pci, text="", font=FONT["body_bold"],
                                        bg=C["bg_active"], fg=C["text"])
        self.lbl_prod_nome.pack(anchor="w")
        self.lbl_prod_saldo = tk.Label(pci, text="", font=FONT["small"],
                                        bg=C["bg_active"], fg=C["text_sec"])
        self.lbl_prod_saldo.pack(anchor="w", pady=(2, 0))

        make_separator(body).pack(fill="x", pady=(20, 0))

        # ── Quantidade ───────────────────────────────────────────────────────
        tk.Label(body, text="QUANTIDADE *", font=FONT["label"],
                 bg=C["bg_card"], fg=C["text_sec"]).pack(anchor="w", pady=(16, 0))
        qt_wrap = tk.Frame(body, bg=C["bg_input"],
                            highlightthickness=1, highlightbackground=C["border"],
                            highlightcolor=C["accent"])
        qt_wrap.pack(fill="x", pady=(6, 14))
        self.entry_qt = tk.Entry(qt_wrap, font=("Segoe UI", 16, "bold"),
                                  bg=C["bg_input"], fg=C["text"],
                                  insertbackground=C["accent"], relief="flat", bd=10)
        self.entry_qt.pack(fill="x")
        self.entry_qt.bind("<FocusIn>",  lambda e: qt_wrap.configure(highlightbackground=C["accent"]))
        self.entry_qt.bind("<FocusOut>", lambda e: qt_wrap.configure(highlightbackground=C["border"]))

        # ── Motivo ───────────────────────────────────────────────────────────
        tk.Label(body, text="MOTIVO / OBSERVAÇÃO", font=FONT["label"],
                 bg=C["bg_card"], fg=C["text_sec"]).pack(anchor="w")
        motivo_wrap = tk.Frame(body, bg=C["bg_input"],
                                highlightthickness=1, highlightbackground=C["border"],
                                highlightcolor=C["accent"])
        motivo_wrap.pack(fill="x", pady=(6, 20))
        self.entry_motivo = tk.Entry(motivo_wrap, font=FONT["body"],
                                      bg=C["bg_input"], fg=C["text"],
                                      insertbackground=C["accent"], relief="flat", bd=8)
        self.entry_motivo.pack(fill="x")
        self.entry_motivo.bind("<FocusIn>",  lambda e: motivo_wrap.configure(highlightbackground=C["accent"]))
        self.entry_motivo.bind("<FocusOut>", lambda e: motivo_wrap.configure(highlightbackground=C["border"]))

        # Feedback
        self.lbl_msg = tk.Label(body, text="", font=FONT["body"],
                                 bg=C["bg_card"], fg=C["danger"], wraplength=310)
        self.lbl_msg.pack(pady=(0, 10))

        # Botão
        self.btn_reg = tk.Button(
            body, text="✓  Confirmar Registro", font=("Segoe UI", 12, "bold"),
            bg=C["success"], fg="white", activebackground="#16A34A",
            activeforeground="white", relief="flat", bd=0, cursor="hand2",
            pady=12, command=self._registrar
        )
        self.btn_reg.pack(fill="x")
        self.btn_reg.bind("<Enter>", lambda e: self.btn_reg.configure(bg="#16A34A"))
        self.btn_reg.bind("<Leave>", lambda e: self.btn_reg.configure(bg=C["success"]))

    def _radio_toggle(self, parent, text, value, color, bg_sel, col):
        def click():
            self.tipo_var.set(value)
            self._update_tipo()

        btn = tk.Button(parent, text=text, font=FONT["body_bold"],
                        bg=C["bg"], fg=C["text_dim"],
                        activebackground=bg_sel, activeforeground=color,
                        relief="flat", bd=0, cursor="hand2", pady=10,
                        command=click)
        btn.grid(row=0, column=col, sticky="ew",
                  padx=(0, 6) if col == 0 else (6, 0))
        btn._color = color
        btn._bg_sel = bg_sel
        btn._value = value
        return btn

    def _update_tipo(self):
        val = self.tipo_var.get()
        for btn in (self.btn_t_entrada, self.btn_t_saida):
            is_sel = btn._value == val
            btn.configure(
                bg=btn._bg_sel if is_sel else C["bg"],
                fg=btn._color if is_sel else C["text_dim"],
                highlightthickness=2 if is_sel else 0,
                highlightbackground=btn._color if is_sel else C["bg"],
            )

    # ── Painel Direito: Histórico ────────────────────────────────────────────
    def _build_history_panel(self):
        right = tk.Frame(self, bg=C["bg"])
        right.grid(row=0, column=1, sticky="nsew", padx=(0, 0))
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)

        # Header
        header = tk.Frame(right, bg=C["bg"], pady=24, padx=28)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(1, weight=1)
        tk.Label(header, text="Histórico Completo", font=("Segoe UI", 20, "bold"),
                 bg=C["bg"], fg=C["text"]).grid(row=0, column=0, sticky="w")

        btn_ref = make_button(header, "↻ Atualizar", self._load_history,
                               variant="ghost", padx=12, pady=7)
        btn_ref.grid(row=0, column=1, sticky="e")

        # Tabela
        tree_wrap = tk.Frame(right, bg=C["border"])
        tree_wrap.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 28))
        tree_wrap.columnconfigure(0, weight=1)
        tree_wrap.rowconfigure(0, weight=1)

        cols = ("data", "produto", "codigo", "tipo", "qty", "motivo", "usuario")
        self.hist_tree = ttk.Treeview(tree_wrap, columns=cols, show="headings")
        col_cfg = [
            ("data",     "Data / Hora",  160, "center"),
            ("produto",  "Produto",      200, "w"),
            ("codigo",   "Código",        95, "center"),
            ("tipo",     "Tipo",          110, "center"),
            ("qty",      "Qtd",            80, "center"),
            ("motivo",   "Motivo",        180, "w"),
            ("usuario",  "Operador",      120, "center"),
        ]
        for cid, label, w, anch in col_cfg:
            self.hist_tree.heading(cid, text=label)
            self.hist_tree.column(cid, width=w, minwidth=50, anchor=anch)

        vsb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.hist_tree.yview)
        self.hist_tree.configure(yscrollcommand=vsb.set)
        self.hist_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        self.hist_tree.tag_configure("entrada", foreground=C["success"])
        self.hist_tree.tag_configure("saida",   foreground=C["danger"])

    # ── Lógica ────────────────────────────────────────────────────────────────
    def _search(self, _e=None):
        termo = self.prod_search.get().strip()
        self.listbox.delete(0, "end")
        if not termo:
            self.lb_frame.pack_forget()
            return
        self._produtos_lista = StockController.listar_produtos(termo)
        for p in self._produtos_lista:
            saldo_txt = f"{p['quantidade']:.2f} {p['unidade']}"
            self.listbox.insert("end", f"  {p['codigo']}  —  {p['nome']}  [{saldo_txt}]")
        if self._produtos_lista:
            self.lb_frame.pack(fill="x", pady=(0, 8))
        else:
            self.lb_frame.pack_forget()

    def _select_produto(self, _e=None):
        sel = self.listbox.curselection()
        if not sel:
            return
        p = self._produtos_lista[sel[0]]
        self._produto_atual = p
        self.prod_search.delete(0, "end")
        self.prod_search.insert(0, f"{p['codigo']} — {p['nome']}")
        self.lb_frame.pack_forget()

        self.lbl_prod_nome.configure(text=f"📦  {p['nome']}")
        cor = C["danger"] if p["quantidade"] <= p["quantidade_min"] else C["text_sec"]
        self.lbl_prod_saldo.configure(
            text=f"Saldo: {p['quantidade']:.2f} {p['unidade']}   ·   Mínimo: {p['quantidade_min']:.2f}",
            fg=cor
        )
        self.prod_card.pack(fill="x", pady=(8, 0))

    def _registrar(self):
        self.lbl_msg.configure(text="")
        if not self._produto_atual:
            self.lbl_msg.configure(text="⚠  Selecione um produto.")
            return
        qt_str = self.entry_qt.get().strip()
        if not qt_str:
            self.lbl_msg.configure(text="⚠  Informe a quantidade.")
            return
        try:
            qt = float(qt_str)
            if qt <= 0:
                raise ValueError
        except ValueError:
            self.lbl_msg.configure(text="⚠  Quantidade deve ser um número positivo.")
            return

        tipo   = self.tipo_var.get()
        motivo = self.entry_motivo.get().strip()

        ok, msg = StockController.registrar_movimentacao(
            produto_id=self._produto_atual["id"],
            tipo=tipo,
            quantidade=qt,
            motivo=motivo,
            usuario_id=session.user["id"],
        )
        if ok:
            self.lbl_msg.configure(text=f"✅  {msg}", fg=C["success"])
            self.entry_qt.delete(0, "end")
            self.entry_motivo.delete(0, "end")
            atualizado = StockController.buscar_produto(self._produto_atual["id"])
            self._produto_atual = atualizado
            self.lbl_prod_saldo.configure(
                text=f"Saldo: {atualizado['quantidade']:.2f} {atualizado['unidade']}   ·   Mínimo: {atualizado['quantidade_min']:.2f}",
                fg=C["danger"] if atualizado["quantidade"] <= atualizado["quantidade_min"] else C["text_sec"]
            )
            self._load_history()
        else:
            self.lbl_msg.configure(text=f"⚠  {msg}", fg=C["danger"])

    def _load_history(self):
        for row in self.hist_tree.get_children():
            self.hist_tree.delete(row)
        movs = StockController.listar_movimentacoes(250)
        for m in movs:
            tipo_icon = "📥 Entrada" if m["tipo"] == "entrada" else "📤 Saída"
            self.hist_tree.insert("", "end", values=(
                m["data_hora"], m["produto_nome"], m["produto_codigo"],
                tipo_icon, f"{m['quantidade']:.2f}",
                m["motivo"] or "—", m["usuario_nome"]
            ), tags=(m["tipo"],))
