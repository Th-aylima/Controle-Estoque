
import tkinter as tk
from tkinter import ttk, messagebox
from controllers.stock_controller import StockController
from controllers.auth_controller import session
from views.theme import C, FONT, make_button, make_input, make_separator


class ProductsView(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=C["bg"])
        self._selected_id = None
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self._build_ui()
        self._load_products()

    def _build_ui(self):
        
        header = tk.Frame(self, bg=C["bg"], pady=24, padx=36)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(1, weight=1)

        left_col = tk.Frame(header, bg=C["bg"])
        left_col.grid(row=0, column=0, sticky="w")
        tk.Label(left_col, text="Produtos", font=("Segoe UI", 22, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(anchor="w")
        tk.Label(left_col, text="Cadastre e gerencie os itens do estoque",
                 font=FONT["body"], bg=C["bg"], fg=C["text_sec"]).pack(anchor="w")

        right_col = tk.Frame(header, bg=C["bg"])
        right_col.grid(row=0, column=1, sticky="e")

        
        search_wrap = tk.Frame(right_col, bg=C["bg_input"],
                                highlightthickness=1, highlightbackground=C["border"],
                                highlightcolor=C["accent"])
        search_wrap.pack(side="left", padx=(0, 12))
        tk.Label(search_wrap, text="🔍", bg=C["bg_input"], fg=C["text_sec"],
                 font=FONT["body"], padx=8).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self._load_products())
        entry = tk.Entry(search_wrap, textvariable=self.search_var,
                          font=FONT["body"], bg=C["bg_input"], fg=C["text"],
                          insertbackground=C["accent"], relief="flat", bd=6, width=22)
        entry.pack(side="left")
        entry.bind("<FocusIn>",  lambda e: search_wrap.configure(highlightbackground=C["accent"]))
        entry.bind("<FocusOut>", lambda e: search_wrap.configure(highlightbackground=C["border"]))

        make_button(right_col, text="＋  Novo Produto", command=self._open_form_new,
                     variant="primary", padx=16, pady=9).pack(side="left")

        
        table_outer = tk.Frame(self, bg=C["bg"], padx=36)
        table_outer.grid(row=1, column=0, sticky="nsew", pady=(0, 0))
        table_outer.columnconfigure(0, weight=1)
        table_outer.rowconfigure(0, weight=1)

        tree_wrap = tk.Frame(table_outer, bg=C["border"])
        tree_wrap.grid(row=0, column=0, sticky="nsew")
        tree_wrap.columnconfigure(0, weight=1)
        tree_wrap.rowconfigure(0, weight=1)

        cols = ("codigo", "nome", "categoria", "quantidade", "qt_min", "unidade", "preco", "status")
        self.tree = ttk.Treeview(tree_wrap, columns=cols, show="headings", selectmode="browse")
        col_conf = [
            ("codigo",     "Código",        110, "center"),
            ("nome",       "Produto",       240, "w"),
            ("categoria",  "Categoria",     140, "center"),
            ("quantidade", "Qtd Atual",      95, "center"),
            ("qt_min",     "Qtd Mín.",       95, "center"),
            ("unidade",    "Unid.",           70, "center"),
            ("preco",      "Preço Custo",   120, "center"),
            ("status",     "Status",         100, "center"),
        ]
        for cid, label, w, anch in col_conf:
            self.tree.heading(cid, text=label, command=lambda c=cid: self._sort(c))
            self.tree.column(cid, width=w, minwidth=50, anchor=anch)

        vsb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        self.tree.tag_configure("critico", background=C["danger_bg"], foreground=C["danger"])
        self.tree.tag_configure("alerta",  background=C["warning_bg"], foreground=C["warning"])
        self.tree.tag_configure("normal",  background=C["bg_card"],    foreground=C["text"])
        self.tree.tag_configure("ok",      background=C["bg_card"],    foreground=C["success"])

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda e: self._open_form_edit())

        
        action_bar = tk.Frame(self, bg=C["bg_card"],
                               highlightthickness=1, highlightbackground=C["border"],
                               padx=36, pady=12)
        action_bar.grid(row=2, column=0, sticky="ew")

        self.lbl_count = tk.Label(action_bar, text="", font=FONT["small"],
                                   bg=C["bg_card"], fg=C["text_sec"])
        self.lbl_count.pack(side="left")

        
        leg = tk.Frame(action_bar, bg=C["bg_card"])
        leg.pack(side="left", padx=24)
        for cor, txt in [(C["danger"], "● Zerado"), (C["warning"], "● Baixo"), (C["success"], "● Adequado")]:
            tk.Label(leg, text=txt, font=FONT["small"], bg=C["bg_card"], fg=cor).pack(side="left", padx=6)

        if session.is_admin:
            self.btn_del = make_button(
                action_bar, text="🗑  Excluir", command=self._delete_selected,
                variant="danger", padx=14, pady=7
            )
            self.btn_del.pack(side="right", padx=(8, 0))
            self.btn_del.configure(state="disabled")

        self.btn_edit = make_button(
            action_bar, text="✏  Editar", command=self._open_form_edit,
            variant="ghost", padx=14, pady=7
        )
        self.btn_edit.pack(side="right")
        self.btn_edit.configure(state="disabled")

    
    def _load_products(self):
        search = self.search_var.get() if hasattr(self, "search_var") else ""
        for row in self.tree.get_children():
            self.tree.delete(row)
        produtos = StockController.listar_produtos(search)
        for p in produtos:
            qt, qt_min = p["quantidade"], p["quantidade_min"]
            if qt <= 0:
                tag, status = "critico", "🔴 Zerado"
            elif qt <= qt_min:
                tag, status = "alerta", "⚠ Baixo"
            elif qt <= qt_min * 1.5:
                tag, status = "normal", "✅ Adequado"
            else:
                tag, status = "ok", "✅ Adequado"
            self.tree.insert("", "end", iid=str(p["id"]), tags=(tag,), values=(
                p["codigo"], p["nome"], p["categoria"],
                f"{qt:.2f}", f"{qt_min:.2f}", p["unidade"],
                f"R$ {p['preco_custo']:.2f}", status
            ))
        total = len(produtos)
        if hasattr(self, "lbl_count"):
            em_alerta = sum(1 for p in produtos if p["quantidade"] <= p["quantidade_min"])
            self.lbl_count.configure(
                text=f"{total} produto(s)  ·  {em_alerta} em alerta"
            )
        self._selected_id = None
        self._update_buttons()

    def _on_select(self, _e=None):
        sel = self.tree.selection()
        self._selected_id = int(sel[0]) if sel else None
        self._update_buttons()

    def _update_buttons(self):
        state = "normal" if self._selected_id else "disabled"
        if hasattr(self, "btn_edit"):
            self.btn_edit.configure(state=state)
        if hasattr(self, "btn_del"):
            self.btn_del.configure(
                state=state if session.is_admin else "disabled"
            )

    def _sort(self, col):
        data = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        try:
            data.sort(key=lambda x: float(x[0].replace("R$ ", "").replace(",", ".")))
        except ValueError:
            data.sort(key=lambda x: x[0].lower())
        for i, (_, k) in enumerate(data):
            self.tree.move(k, "", i)

    def _open_form_new(self):
        ProductForm(self, title="Novo Produto", produto=None,
                     on_save=self._load_products)

    def _open_form_edit(self):
        if not self._selected_id:
            return
        p = StockController.buscar_produto(self._selected_id)
        if p:
            ProductForm(self, title="Editar Produto", produto=p,
                         on_save=self._load_products)

    def _delete_selected(self):
        if not self._selected_id or not session.is_admin:
            return
        p = StockController.buscar_produto(self._selected_id)
        if not p:
            return
        if messagebox.askyesno(
            "Confirmar Exclusão",
            f"Excluir '{p['nome']}'?\nEsta ação não pode ser desfeita.",
            icon="warning", parent=self
        ):
            ok, msg = StockController.excluir_produto(self._selected_id)
            if ok:
                messagebox.showinfo("Sucesso", msg, parent=self)
            else:
                messagebox.showerror("Erro", msg, parent=self)
            self._load_products()



class ProductForm(tk.Toplevel):
    UNIDADES   = ["un", "cx", "kg", "lt", "mt", "pc", "pct", "par"]
    CATEGORIAS = ["Escritório", "Informática", "Higiene", "Alimentação",
                  "Limpeza", "Manutenção", "Ferramentas", "Outros"]

    def __init__(self, master, title, produto, on_save):
        super().__init__(master)
        self.produto = produto
        self.on_save = on_save
        self.title(f"StockPro — {title}")
        self.configure(bg=C["bg"])
        self.resizable(False, False)
        w, h = 560, 680
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.grab_set()
        self._build()
        if produto:
            self._fill(produto)

    def _build(self):
        
        title_bar = tk.Frame(self, bg=C["accent_dark"], pady=12, padx=24)
        title_bar.pack(fill="x")
        tk.Label(title_bar, text=f"{'Editar' if self.produto else 'Novo'} Produto",
                 font=FONT["h2"], bg=C["accent_dark"], fg="white").pack(side="left")
        tk.Button(title_bar, text="✕", font=FONT["body_bold"],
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
        inner.columnconfigure(0, weight=1)
        inner.columnconfigure(1, weight=1)

        self.fields = {}
        campos_grid = [
            [("codigo",  "Código *"), ("categoria", "Categoria *", "combo", self.CATEGORIAS)],
            [("nome",    "Nome do Produto *", "entry_wide"), None],
            [("quantidade", "Quantidade Inicial *"), ("quantidade_min", "Qtd. Mínima *")],
            [("preco_custo", "Preço de Custo (R$) *"), ("unidade", "Unidade *", "combo", self.UNIDADES)],
            [("descricao", "Descrição / Observações", "entry_wide"), None],
        ]

        for row_idx, row_items in enumerate(campos_grid):
            for col_idx, item in enumerate(row_items):
                if item is None:
                    continue
                if len(item) == 2:
                    key, label = item
                    tipo = "entry"
                elif len(item) == 3:
                    key, label, tipo = item
                    opts = None
                else:
                    key, label, tipo, opts = item

                colspan = 2 if tipo == "entry_wide" else 1

                cell = tk.Frame(inner, bg=C["bg_card"])
                cell.grid(row=row_idx, column=col_idx, columnspan=colspan,
                           sticky="ew", padx=(0, 12 if col_idx == 0 and colspan == 1 else 0),
                           pady=6)
                cell.columnconfigure(0, weight=1)

                tk.Label(cell, text=label, font=FONT["label"],
                          bg=C["bg_card"], fg=C["text_sec"]).pack(anchor="w")

                if tipo in ("entry", "entry_wide"):
                    frame, entry = make_input(cell)
                    frame.pack(fill="x", pady=(4, 0))
                    self.fields[key] = entry
                elif tipo == "combo":
                    var = tk.StringVar()
                    cb = ttk.Combobox(cell, textvariable=var, values=opts,
                                       state="readonly", font=FONT["body"])
                    cb.pack(fill="x", pady=(4, 0))
                    cb.var = var
                    self.fields[key] = cb

        
        self.lbl_erro = tk.Label(outer, text="", font=FONT["body"],
                                   bg=C["bg"], fg=C["danger"], wraplength=480)
        self.lbl_erro.pack(pady=(12, 0))

        
        btn_row = tk.Frame(outer, bg=C["bg"])
        btn_row.pack(fill="x", pady=(8, 0))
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

    def _fill(self, p):
        for k in ("codigo", "nome", "categoria", "unidade",
                  "quantidade", "quantidade_min", "preco_custo", "descricao"):
            self._set(k, p[k])

    def _save(self):
        dados = {k: self._get(k) for k in self.fields}
        obrigatorios = ["codigo", "nome", "categoria", "unidade",
                        "quantidade", "quantidade_min", "preco_custo"]
        for f in obrigatorios:
            if not dados.get(f, ""):
                self.lbl_erro.configure(text=f"⚠  Campo obrigatório: {f}")
                return
        for f in ["quantidade", "quantidade_min", "preco_custo"]:
            try:
                v = float(dados[f])
                if v < 0:
                    raise ValueError
                dados[f] = v
            except ValueError:
                self.lbl_erro.configure(text=f"⚠  '{f}' deve ser um número positivo.")
                return

        if self.produto:
            ok, msg = StockController.atualizar_produto(self.produto["id"], dados)
        else:
            ok, msg = StockController.cadastrar_produto(dados)

        if ok:
            messagebox.showinfo("Sucesso", msg, parent=self)
            self.on_save()
            self.destroy()
        else:
            self.lbl_erro.configure(text=f"⚠  {msg}")
