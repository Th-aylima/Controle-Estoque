"""
Dashboard — KPI cards, alertas e movimentações recentes.
"""
import tkinter as tk
from tkinter import ttk
from controllers.stock_controller import StockController
from views.theme import C, FONT, make_button, make_separator


class DashboardView(tk.Frame):
    def __init__(self, master, show_movements=None, show_products=None):
        super().__init__(master, bg=C["bg"])
        self.show_movements = show_movements
        self.show_products   = show_products
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self._build_ui()
        self.after(100, self._load_data)  # garante que widgets estão renderizados

    # ── Construção do layout ──────────────────────────────────────────────────
    def _build_ui(self):
        # Header fixo (não scrolla)
        header = tk.Frame(self, bg=C["bg"], pady=24, padx=36)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(1, weight=1)

        title_col = tk.Frame(header, bg=C["bg"])
        title_col.grid(row=0, column=0, sticky="w")
        tk.Label(title_col, text="Dashboard", font=("Segoe UI", 22, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(anchor="w")
        tk.Label(title_col, text="Visão geral do estoque em tempo real",
                 font=FONT["body"], bg=C["bg"], fg=C["text_sec"]).pack(anchor="w")

        btn_ref = make_button(header, "↻  Atualizar", self._load_data,
                               variant="ghost", padx=14, pady=7)
        btn_ref.grid(row=0, column=1, sticky="e")

        
        content_outer = tk.Frame(self, bg=C["bg"])
        content_outer.grid(row=1, column=0, sticky="nsew")
        content_outer.columnconfigure(0, weight=1)
        content_outer.rowconfigure(0, weight=1)

        
        self._canvas = tk.Canvas(content_outer, bg=C["bg"], highlightthickness=0)
        vsb = ttk.Scrollbar(content_outer, orient="vertical", command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=vsb.set)

        self._canvas.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        
        self._scroll_frame = tk.Frame(self._canvas, bg=C["bg"])
        self._win_id = self._canvas.create_window((0, 0), window=self._scroll_frame, anchor="nw")

        self._scroll_frame.bind("<Configure>", self._on_frame_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)
        self._canvas.bind("<MouseWheel>", self._on_mousewheel)
        self._scroll_frame.bind("<MouseWheel>", self._on_mousewheel)

        self._scroll_frame.columnconfigure(0, weight=1)

        
        self.kpi_frame = tk.Frame(self._scroll_frame, bg=C["bg"])
        self.kpi_frame.pack(fill="x", padx=36, pady=(8, 28))
        for i in range(4):
            self.kpi_frame.columnconfigure(i, weight=1)

        
        alert_hdr = tk.Frame(self._scroll_frame, bg=C["bg"])
        alert_hdr.pack(fill="x", padx=36, pady=(0, 10))
        alert_hdr.columnconfigure(1, weight=1)

        left_a = tk.Frame(alert_hdr, bg=C["bg"])
        left_a.grid(row=0, column=0, sticky="w")
        tk.Label(left_a, text="⚠  Produtos com Estoque Crítico",
                 font=FONT["h2"], bg=C["bg"], fg=C["warning"]).pack(side="left")

        if self.show_products:
            btn_vp = tk.Button(
                alert_hdr, text="Ver todos →", font=FONT["small_bold"],
                bg=C["bg"], fg=C["accent"], activebackground=C["bg"],
                activeforeground=C["accent_light"], relief="flat", bd=0,
                cursor="hand2", command=self.show_products
            )
            btn_vp.grid(row=0, column=1, sticky="e")

        
        alert_wrap = tk.Frame(self._scroll_frame, bg=C["border"])
        alert_wrap.pack(fill="x", padx=36, pady=(0, 28))
        self.alert_tree = self._make_tree(
            alert_wrap,
            cols=[
                ("codigo",    "Código",      100, "center"),
                ("nome",      "Produto",     230, "w"),
                ("categoria", "Categoria",   140, "center"),
                ("qt_atual",  "Qtd Atual",    90, "center"),
                ("qt_min",    "Qtd Mínima",  100, "center"),
                ("unidade",   "Unid.",         70, "center"),
                ("status",    "Status",       100, "center"),
            ],
            height=7,
        )
        self.alert_tree.tag_configure("critico", background=C["danger_bg"],  foreground=C["danger"])
        self.alert_tree.tag_configure("baixo",   background=C["warning_bg"], foreground=C["warning"])
        self.alert_tree.tag_configure("vazio",   foreground=C["text_sec"])

        
        mov_hdr = tk.Frame(self._scroll_frame, bg=C["bg"])
        mov_hdr.pack(fill="x", padx=36, pady=(0, 10))
        mov_hdr.columnconfigure(1, weight=1)

        tk.Label(mov_hdr, text="🕐  Movimentações Recentes",
                 font=FONT["h2"], bg=C["bg"], fg=C["text"]).grid(row=0, column=0, sticky="w")

        if self.show_movements:
            btn_mov = tk.Button(
                mov_hdr, text="Registrar nova →", font=FONT["small_bold"],
                bg=C["accent_glow"], fg=C["accent_light"],
                activebackground=C["accent_dark"], activeforeground="white",
                relief="flat", bd=0, cursor="hand2", padx=12, pady=5,
                command=self.show_movements
            )
            btn_mov.grid(row=0, column=1, sticky="e")
            btn_mov.bind("<Enter>", lambda e: btn_mov.configure(bg=C["accent_dark"]))
            btn_mov.bind("<Leave>", lambda e: btn_mov.configure(bg=C["accent_glow"]))

        mov_wrap = tk.Frame(self._scroll_frame, bg=C["border"])
        mov_wrap.pack(fill="x", padx=36, pady=(0, 36))
        self.mov_tree = self._make_tree(
            mov_wrap,
            cols=[
                ("data",      "Data / Hora",  165, "center"),
                ("produto",   "Produto",      210, "w"),
                ("tipo",      "Tipo",          110, "center"),
                ("quantidade","Quantidade",    100, "center"),
                ("motivo",    "Motivo",        190, "w"),
                ("usuario",   "Operador",      130, "center"),
            ],
            height=9,
        )
        self.mov_tree.tag_configure("entrada", foreground=C["success"])
        self.mov_tree.tag_configure("saida",   foreground=C["danger"])

    
    def _make_tree(self, parent, cols, height=8) -> ttk.Treeview:
        tree = ttk.Treeview(parent, columns=[c[0] for c in cols],
                             show="headings", height=height)
        for cid, label, w, anch in cols:
            tree.heading(cid, text=label)
            tree.column(cid, width=w, minwidth=40, anchor=anch)
        vsb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        return tree

    def _on_frame_configure(self, _e):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, e):
        self._canvas.itemconfig(self._win_id, width=e.width)

    def _on_mousewheel(self, e):
        self._canvas.yview_scroll(-1 * (e.delta // 120), "units")

    
    def _build_kpis(self, stats: dict):
        for w in self.kpi_frame.winfo_children():
            w.destroy()

        kpi_data = [
            ("📦", "Total de Produtos",  str(stats["total_produtos"]),  C["accent"],  C["accent_glow"]),
            ("⚠",  "Em Alerta",          str(stats["em_alerta"]),       C["warning"], C["warning_bg"]),
            ("📥", "Entradas Hoje",       f"{stats['entradas_hoje']:.0f}", C["success"], C["success_bg"]),
            ("📤", "Saídas Hoje",         f"{stats['saidas_hoje']:.0f}",  C["danger"],  C["danger_bg"]),
        ]

        for i, (icon, label, value, color, bg) in enumerate(kpi_data):
            card = tk.Frame(self.kpi_frame, bg=C["bg_card"],
                             highlightthickness=1, highlightbackground=C["border"])
            card.grid(row=0, column=i,
                       padx=(0, 14) if i < 3 else 0,
                       sticky="ew")

            inner = tk.Frame(card, bg=C["bg_card"], padx=22, pady=18)
            inner.pack(fill="both")

            
            icon_box = tk.Frame(inner, bg=bg, width=42, height=42)
            icon_box.pack(anchor="w")
            icon_box.pack_propagate(False)
            tk.Label(icon_box, text=icon, font=("Segoe UI", 18),
                     bg=bg, fg=color).place(relx=0.5, rely=0.5, anchor="center")

            tk.Label(inner, text=value, font=("Segoe UI", 30, "bold"),
                     bg=C["bg_card"], fg=color).pack(anchor="w", pady=(10, 2))
            tk.Label(inner, text=label, font=FONT["small"],
                     bg=C["bg_card"], fg=C["text_sec"]).pack(anchor="w")

            
            tk.Frame(card, bg=color, height=3).pack(fill="x", side="bottom")

    
    def _load_data(self):
        
        stats = StockController.obter_estatisticas()
        self._build_kpis(stats)

        
        for row in self.alert_tree.get_children():
            self.alert_tree.delete(row)
        alertas = StockController.produtos_em_alerta()
        if alertas:
            for p in alertas:
                if p["quantidade"] <= 0:
                    tag, status = "critico", "🔴 Zerado"
                else:
                    tag, status = "baixo", "⚠ Baixo"
                self.alert_tree.insert("", "end", values=(
                    p["codigo"], p["nome"], p["categoria"],
                    f"{p['quantidade']:.2f}", f"{p['quantidade_min']:.2f}",
                    p["unidade"], status
                ), tags=(tag,))
        else:
            self.alert_tree.insert("", "end", values=(
                "—", "✅  Nenhum produto em alerta no momento",
                "—", "—", "—", "—", "—"
            ), tags=("vazio",))

        
        for row in self.mov_tree.get_children():
            self.mov_tree.delete(row)
        movs = StockController.listar_movimentacoes(30)
        for m in movs:
            tipo_icon = "📥 Entrada" if m["tipo"] == "entrada" else "📤 Saída"
            self.mov_tree.insert("", "end", values=(
                m["data_hora"], m["produto_nome"], tipo_icon,
                f"{m['quantidade']:.2f}", m["motivo"] or "—", m["usuario_nome"]
            ), tags=(m["tipo"],))
