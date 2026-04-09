"""
Sistema de Design Centralizado — StockPro.
Todos os tokens de cor, fonte, estilo e helpers de widget reutilizáveis.
"""
import tkinter as tk
from tkinter import ttk

# ── Paleta de Cores ─────────────────────────────────────────────────────────
C = {
    # Fundos
    "bg":           "#0B0D14",
    "bg_card":      "#131621",
    "bg_sidebar":   "#0E1018",
    "bg_input":     "#1A1D2E",
    "bg_hover":     "#1E2235",
    "bg_active":    "#1C2347",

    # Destaques
    "accent":       "#5B7CFA",
    "accent_light": "#7B99FF",
    "accent_dark":  "#3A57C7",
    "accent_glow":  "#2A3860",

    # Semânticas
    "success":      "#10B981",
    "success_bg":   "#0D2E22",
    "warning":      "#F59E0B",
    "warning_bg":   "#2C1F09",
    "danger":       "#EF4444",
    "danger_bg":    "#2E1010",
    "info":         "#06B6D4",
    "info_bg":      "#082429",

    # Texto
    "text":         "#E8EAF6",
    "text_sec":     "#7986C1",
    "text_dim":     "#4A5284",

    # Bordas
    "border":       "#1F2340",
    "border_light": "#2A2F52",

    # Sidebar nav
    "nav_indicator":"#5B7CFA",
}

# ── Tipografia ───────────────────────────────────────────────────────────────
FONT = {
    "display":   ("Segoe UI", 24, "bold"),
    "h1":        ("Segoe UI", 18, "bold"),
    "h2":        ("Segoe UI", 14, "bold"),
    "h3":        ("Segoe UI", 12, "bold"),
    "body":      ("Segoe UI", 11),
    "body_bold": ("Segoe UI", 11, "bold"),
    "small":     ("Segoe UI", 9),
    "small_bold":("Segoe UI", 9, "bold"),
    "mono":      ("Consolas", 10),
    "label":     ("Segoe UI", 9, "bold"),
}


def apply_global_styles(widget: tk.Misc):
    """Aplica os estilos ttk globais na janela raiz."""
    style = ttk.Style(widget)
    style.theme_use("clam")

    # Treeview
    style.configure("Treeview",
        background=C["bg_card"],
        foreground=C["text"],
        fieldbackground=C["bg_card"],
        font=FONT["body"],
        rowheight=36,
        borderwidth=0,
        relief="flat",
    )
    style.configure("Treeview.Heading",
        background=C["bg_sidebar"],
        foreground=C["text_sec"],
        font=FONT["small_bold"],
        relief="flat",
        borderwidth=0,
        padding=(8, 6),
    )
    style.map("Treeview",
        background=[("selected", C["accent"])],
        foreground=[("selected", "white")])
    style.map("Treeview.Heading",
        background=[("active", C["bg_hover"])])

    # Scrollbar
    style.configure("Thin.Vertical.TScrollbar",
        background=C["bg_card"],
        troughcolor=C["bg"],
        arrowcolor=C["text_dim"],
        borderwidth=0,
        width=8,
    )
    style.configure("TScrollbar",
        background=C["bg_card"],
        troughcolor=C["bg"],
        arrowcolor=C["text_dim"],
        borderwidth=0,
    )

    # Combobox
    style.configure("TCombobox",
        fieldbackground=C["bg_input"],
        background=C["bg_input"],
        foreground=C["text"],
        arrowcolor=C["accent"],
        selectbackground=C["accent"],
        selectforeground="white",
        insertcolor=C["accent"],
        borderwidth=0,
        relief="flat",
    )
    style.map("TCombobox",
        fieldbackground=[("readonly", C["bg_input"])],
        foreground=[("disabled", C["text_dim"])],
    )

    # Separator
    style.configure("TSeparator", background=C["border"])


# ── Widgets Reutilizáveis ────────────────────────────────────────────────────

def make_card(parent, padx=24, pady=20, **kw) -> tk.Frame:
    """Frame com aparência de card."""
    outer = tk.Frame(parent, bg=C["bg_card"],
                     highlightthickness=1, highlightbackground=C["border"])
    outer.configure(**kw)
    inner = tk.Frame(outer, bg=C["bg_card"], padx=padx, pady=pady)
    inner.pack(fill="both", expand=True)
    inner._outer = outer
    return inner


def make_input(parent, show="", placeholder="") -> tuple[tk.Frame, tk.Entry]:
    """Input estilizado. Retorna (frame_container, entry)."""
    frame = tk.Frame(parent, bg=C["bg_input"],
                     highlightthickness=1, highlightbackground=C["border"],
                     highlightcolor=C["accent"])
    entry = tk.Entry(
        frame, font=FONT["body"], bg=C["bg_input"], fg=C["text"],
        insertbackground=C["accent"], relief="flat", bd=10,
        show=show, disabledbackground=C["bg_input"],
    )
    entry.pack(fill="x")

    def on_focus_in(_e):
        frame.configure(highlightbackground=C["accent"])
        if entry.get() == placeholder and placeholder:
            entry.delete(0, "end")
            entry.configure(fg=C["text"])

    def on_focus_out(_e):
        frame.configure(highlightbackground=C["border"])
        if not entry.get() and placeholder:
            entry.insert(0, placeholder)
            entry.configure(fg=C["text_dim"])

    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)
    return frame, entry


def make_button(parent, text, command, variant="primary", **kw) -> tk.Button:
    """Botão estilizado com hover effect. Parâmetros em kw sobrescrevem os padrões."""
    palettes = {
        "primary":   (C["accent"],      C["accent_light"], "white"),
        "success":   (C["success"],     "#14D69A",         "white"),
        "danger":    (C["danger"],      "#FF6B6B",         "white"),
        "ghost":     (C["bg_card"],     C["bg_hover"],     C["text_sec"]),
        "outline":   (C["bg_active"],   C["accent_dark"],  C["accent_light"]),
    }
    bg, hover, fg = palettes.get(variant, palettes["primary"])

    # Permite override de font via kwargs sem causar argumento duplicado
    font = kw.pop("font", FONT["body_bold"])

    btn = tk.Button(
        parent, text=text, font=font,
        bg=bg, fg=fg, activebackground=hover, activeforeground=fg,
        relief="flat", bd=0, cursor="hand2", command=command,
        **kw
    )
    btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
    btn.bind("<Leave>", lambda e: btn.configure(bg=bg))
    return btn


def make_badge(parent, text, variant="info") -> tk.Label:
    """Badge colorido com texto."""
    palettes = {
        "success": (C["success_bg"], C["success"]),
        "warning": (C["warning_bg"], C["warning"]),
        "danger":  (C["danger_bg"],  C["danger"]),
        "info":    (C["info_bg"],    C["info"]),
        "accent":  (C["accent_glow"],C["accent_light"]),
    }
    bg, fg = palettes.get(variant, palettes["info"])
    return tk.Label(parent, text=text, font=FONT["small_bold"],
                     bg=bg, fg=fg, padx=8, pady=3)


def make_separator(parent, orient="horizontal", padx=0) -> tk.Frame:
    """Linha separadora."""
    if orient == "horizontal":
        return tk.Frame(parent, bg=C["border"], height=1)
    return tk.Frame(parent, bg=C["border"], width=1)


def make_section_header(parent, title: str, subtitle: str = "") -> tk.Frame:
    """Cabeçalho de seção padrão."""
    frame = tk.Frame(parent, bg=C["bg"])
    tk.Label(frame, text=title, font=FONT["h1"], bg=C["bg"], fg=C["text"]).pack(anchor="w")
    if subtitle:
        tk.Label(frame, text=subtitle, font=FONT["body"],
                 bg=C["bg"], fg=C["text_sec"]).pack(anchor="w", pady=(2, 0))
    return frame


def scrollable(parent) -> tuple[tk.Canvas, tk.Frame]:
    """Cria área scrollável. Retorna (canvas, frame_interno).
    O frame interno acompanha automaticamente a largura do canvas.
    """
    canvas = tk.Canvas(parent, bg=C["bg"], highlightthickness=0)
    sb = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    frame = tk.Frame(canvas, bg=C["bg"])

    # Atualiza scrollregion quando o conteúdo muda
    frame.bind("<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    win_id = canvas.create_window((0, 0), window=frame, anchor="nw")

    # Sincroniza largura do frame interno com a largura do canvas
    def _on_canvas_resize(e):
        canvas.itemconfig(win_id, width=e.width)

    canvas.bind("<Configure>", _on_canvas_resize)
    canvas.configure(yscrollcommand=sb.set)

    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    def on_mousewheel(e):
        canvas.yview_scroll(-1 * (e.delta // 120), "units")
    canvas.bind("<MouseWheel>", on_mousewheel)
    frame.bind("<MouseWheel>", on_mousewheel)

    return canvas, frame
