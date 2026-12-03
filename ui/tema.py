import ctypes
import sys
import tkinter as tk
from tkinter import ttk

PALETAS = {
    "escuro": {
        "fundo": "#1E1E24",
        "superficie": "#25252B",
        "hover": "#2D2D35",
        "borda": "#303036",
        "primaria": "#FF6B00",
        "primaria_ativa": "#E86304",
        "texto": "#FFFFFF",
        "texto_corpo": "#E8E8E9",
        "texto_secundario": "#B0B0B2",
        "texto_desabilitado": "#6E6E72",
        "texto_sobre_primaria": "#FFFFFF",
    },
    "claro": {
        "fundo": "#FFFFFF",
        "superficie": "#F8F8F9",
        "hover": "#F1F1F2",
        "borda": "#E4E4E5",
        "primaria": "#FF6B00",
        "primaria_ativa": "#E86304",
        "texto": "#1E1E24",
        "texto_corpo": "#2C2C32",
        "texto_secundario": "#68686C",
        "texto_desabilitado": "#A5A5A7",
        "texto_sobre_primaria": "#FFFFFF",
    },
}

COR_FUNDO = PALETAS["escuro"]["fundo"]
COR_SUPERFICIE = PALETAS["escuro"]["superficie"]
COR_HOVER = PALETAS["escuro"]["hover"]
COR_BORDA = PALETAS["escuro"]["borda"]
COR_PRIMARIA = PALETAS["escuro"]["primaria"]
COR_PRIMARIA_ATIVA = PALETAS["escuro"]["primaria_ativa"]
COR_TEXTO = PALETAS["escuro"]["texto"]
COR_TEXTO_CORPO = PALETAS["escuro"]["texto_corpo"]
COR_TEXTO_SECUNDARIO = PALETAS["escuro"]["texto_secundario"]
COR_TEXTO_DESABILITADO = PALETAS["escuro"]["texto_desabilitado"]

_MODO_ATUAL = "escuro"


def normalizar_modo(modo: str) -> str:
    return "claro" if str(modo).strip().lower() == "claro" else "escuro"


def obter_paleta(modo: str | None = None) -> dict:
    chave = normalizar_modo(modo or _MODO_ATUAL)
    return PALETAS[chave]


def aplicar_barra_titulo_escura(janela: tk.Misc, escuro: bool = True):
    """Alterna a barra de título nativa do Windows 10/11 entre escuro e claro via DWM."""
    if sys.platform != "win32":
        return
    try:
        janela.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(janela.winfo_id())
        if not hwnd:
            hwnd = janela.winfo_id()
        valor = ctypes.c_int(1 if escuro else 0)
        for attr in (20, 19):
            res = ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, attr, ctypes.byref(valor), ctypes.sizeof(valor)
            )
            if res == 0:
                break
    except Exception:
        pass


def configurar_estilo_ttk(root: tk.Misc, modo: str = "escuro") -> dict:
    """Aplica o tema robsonmaia-dev (escuro ou claro) sobre o tema clam do ttk."""
    global _MODO_ATUAL
    _MODO_ATUAL = normalizar_modo(modo)
    p = PALETAS[_MODO_ATUAL]

    root.configure(bg=p["fundo"])

    estilo = ttk.Style(root)
    if estilo.theme_use() != "clam":
        estilo.theme_use("clam")

    estilo.configure(
        ".",
        background=p["fundo"],
        foreground=p["texto_corpo"],
        bordercolor=p["borda"],
        darkcolor=p["borda"],
        lightcolor=p["borda"],
        troughcolor=p["superficie"],
        selectbackground=p["primaria"],
        selectforeground=p["texto_sobre_primaria"],
        focuscolor=p["primaria"],
        font=("Segoe UI", 9),
    )

    estilo.configure("TFrame", background=p["fundo"])

    estilo.configure(
        "TLabelframe",
        background=p["fundo"],
        bordercolor=p["borda"],
        lightcolor=p["borda"],
        darkcolor=p["borda"],
        relief="solid",
        borderwidth=1,
    )
    estilo.configure(
        "TLabelframe.Label",
        background=p["fundo"],
        foreground=p["texto"],
        font=("Segoe UI", 9, "bold"),
    )

    estilo.configure("TLabel", background=p["fundo"], foreground=p["texto_corpo"])
    estilo.configure("Secundario.TLabel", background=p["fundo"], foreground=p["texto_secundario"])
    estilo.configure(
        "TituloApp.TLabel",
        background=p["fundo"],
        foreground=p["texto"],
        font=("Segoe UI", 12, "bold"),
    )

    estilo.configure(
        "TEntry",
        fieldbackground=p["superficie"],
        foreground=p["texto"],
        insertcolor=p["primaria"],
        bordercolor=p["borda"],
        lightcolor=p["borda"],
        darkcolor=p["borda"],
        padding=(6, 4),
    )
    estilo.map(
        "TEntry",
        bordercolor=[("focus", p["primaria"])],
        lightcolor=[("focus", p["primaria"])],
        darkcolor=[("focus", p["primaria"])],
    )

    for widget_cls in ("TCheckbutton", "TRadiobutton"):
        estilo.configure(
            widget_cls,
            background=p["fundo"],
            foreground=p["texto_corpo"],
            indicatorbackground=p["superficie"],
            indicatorforeground=p["primaria"],
            focuscolor=p["borda"],
            padding=(2, 2),
        )
        estilo.map(
            widget_cls,
            background=[("active", p["fundo"])],
            foreground=[("active", p["texto"])],
            indicatorbackground=[("selected", p["primaria"]), ("active", p["hover"])],
            indicatorforeground=[("selected", p["texto_sobre_primaria"])],
        )

    estilo.configure(
        "TButton",
        background=p["fundo"],
        foreground=p["texto"],
        bordercolor=p["primaria"],
        lightcolor=p["primaria"],
        darkcolor=p["primaria"],
        focuscolor=p["primaria"],
        relief="solid",
        borderwidth=1,
        padding=(10, 4),
        font=("Segoe UI", 9),
    )
    estilo.map(
        "TButton",
        background=[("active", p["superficie"]), ("pressed", p["hover"]), ("disabled", p["fundo"])],
        foreground=[("disabled", p["texto_desabilitado"])],
        bordercolor=[("disabled", p["borda"])],
        lightcolor=[("disabled", p["borda"])],
        darkcolor=[("disabled", p["borda"])],
    )

    estilo.configure(
        "Sutil.TButton",
        background=p["superficie"],
        foreground=p["texto_corpo"],
        bordercolor=p["borda"],
        lightcolor=p["borda"],
        darkcolor=p["borda"],
        focuscolor=p["primaria"],
        relief="solid",
        borderwidth=1,
        padding=(8, 4),
        font=("Segoe UI", 9),
    )
    estilo.map(
        "Sutil.TButton",
        background=[("active", p["hover"]), ("pressed", p["borda"])],
        foreground=[("active", p["texto"])],
        bordercolor=[("active", p["primaria"])],
        lightcolor=[("active", p["primaria"])],
        darkcolor=[("active", p["primaria"])],
    )

    estilo.configure(
        "Primario.TButton",
        background=p["primaria"],
        foreground=p["texto_sobre_primaria"],
        bordercolor=p["primaria"],
        lightcolor=p["primaria"],
        darkcolor=p["primaria"],
        focuscolor=p["texto_sobre_primaria"],
        relief="flat",
        borderwidth=1,
        padding=(12, 5),
        font=("Segoe UI", 9, "bold"),
    )
    estilo.map(
        "Primario.TButton",
        background=[("active", p["primaria_ativa"]), ("pressed", p["primaria_ativa"]), ("disabled", p["superficie"])],
        foreground=[("disabled", p["texto_desabilitado"])],
    )

    estilo.configure(
        "Treeview",
        background=p["superficie"],
        fieldbackground=p["superficie"],
        foreground=p["texto_corpo"],
        bordercolor=p["borda"],
        lightcolor=p["borda"],
        darkcolor=p["borda"],
        rowheight=24,
        font=("Segoe UI", 9),
    )
    estilo.map(
        "Treeview",
        background=[("selected", p["primaria"])],
        foreground=[("selected", p["texto_sobre_primaria"])],
    )

    estilo.configure(
        "Treeview.Heading",
        background=p["fundo"],
        foreground=p["texto"],
        bordercolor=p["borda"],
        lightcolor=p["borda"],
        darkcolor=p["borda"],
        relief="flat",
        padding=(6, 4),
        font=("Segoe UI", 9, "bold"),
    )
    estilo.map(
        "Treeview.Heading",
        background=[("active", p["hover"])],
    )

    estilo.configure(
        "Vertical.TScrollbar",
        background=p["borda"],
        troughcolor=p["superficie"],
        bordercolor=p["fundo"],
        lightcolor=p["borda"],
        darkcolor=p["borda"],
        arrowcolor=p["texto_secundario"],
        relief="flat",
    )
    estilo.map(
        "Vertical.TScrollbar",
        background=[("active", p["primaria"])],
        arrowcolor=[("active", p["texto"])],
    )

    return p


def _vincular_hover_dinamico(botao: tk.Button):
    def _entrar(_e):
        if str(botao["state"]) == tk.DISABLED:
            return
        p = obter_paleta()
        tipo = getattr(botao, "_tema_tipo", "secundario")
        if tipo == "primario":
            botao.configure(bg=p["primaria_ativa"])
        elif tipo == "sutil":
            botao.configure(bg=p["hover"], highlightbackground=p["primaria"])
        else:
            botao.configure(bg=p["superficie"])

    def _sair(_e):
        p = obter_paleta()
        tipo = getattr(botao, "_tema_tipo", "secundario")
        if tipo == "primario":
            botao.configure(bg=p["primaria"])
        elif tipo == "sutil":
            botao.configure(bg=p["superficie"], highlightbackground=p["borda"])
        else:
            botao.configure(bg=p["fundo"])

    botao.bind("<Enter>", _entrar, add="+")
    botao.bind("<Leave>", _sair, add="+")


def aplicar_estilo_botao(botao: tk.Button, modo: str | None = None):
    p = obter_paleta(modo)
    tipo = getattr(botao, "_tema_tipo", "secundario")
    if tipo == "primario":
        botao.configure(
            bg=p["primaria"],
            fg=p["texto_sobre_primaria"],
            activebackground=p["primaria_ativa"],
            activeforeground=p["texto_sobre_primaria"],
            disabledforeground=p["texto_desabilitado"],
        )
    elif tipo == "sutil":
        botao.configure(
            bg=p["superficie"],
            fg=p["texto_corpo"],
            activebackground=p["hover"],
            activeforeground=p["texto"],
            disabledforeground=p["texto_desabilitado"],
            highlightbackground=p["borda"],
            highlightcolor=p["primaria"],
        )
    else:
        botao.configure(
            bg=p["fundo"],
            fg=p["texto"],
            activebackground=p["superficie"],
            activeforeground=p["texto"],
            disabledforeground=p["texto_desabilitado"],
            highlightbackground=p["primaria"],
            highlightcolor=p["primaria"],
        )


def criar_botao_primario(parent: tk.Misc, **kwargs) -> tk.Button:
    p = obter_paleta()
    opcoes = {
        "bg": p["primaria"],
        "fg": p["texto_sobre_primaria"],
        "activebackground": p["primaria_ativa"],
        "activeforeground": p["texto_sobre_primaria"],
        "disabledforeground": p["texto_desabilitado"],
        "relief": "flat",
        "bd": 0,
        "highlightthickness": 0,
        "cursor": "hand2",
        "font": ("Segoe UI", 9, "bold"),
    }
    opcoes.update(kwargs)
    btn = tk.Button(parent, **opcoes)
    btn._tema_tipo = "primario"
    _vincular_hover_dinamico(btn)
    return btn


def criar_botao_secundario(parent: tk.Misc, **kwargs) -> tk.Button:
    p = obter_paleta()
    opcoes = {
        "bg": p["fundo"],
        "fg": p["texto"],
        "activebackground": p["superficie"],
        "activeforeground": p["texto"],
        "disabledforeground": p["texto_desabilitado"],
        "relief": "flat",
        "bd": 0,
        "highlightbackground": p["primaria"],
        "highlightcolor": p["primaria"],
        "highlightthickness": 1,
        "cursor": "hand2",
        "font": ("Segoe UI", 9, "bold"),
    }
    opcoes.update(kwargs)
    btn = tk.Button(parent, **opcoes)
    btn._tema_tipo = "secundario"
    _vincular_hover_dinamico(btn)
    return btn


def criar_botao_sutil(parent: tk.Misc, **kwargs) -> tk.Button:
    p = obter_paleta()
    opcoes = {
        "bg": p["superficie"],
        "fg": p["texto_corpo"],
        "activebackground": p["hover"],
        "activeforeground": p["texto"],
        "disabledforeground": p["texto_desabilitado"],
        "relief": "flat",
        "bd": 0,
        "highlightbackground": p["borda"],
        "highlightcolor": p["primaria"],
        "highlightthickness": 1,
        "cursor": "hand2",
        "font": ("Segoe UI", 9),
    }
    opcoes.update(kwargs)
    btn = tk.Button(parent, **opcoes)
    btn._tema_tipo = "sutil"
    _vincular_hover_dinamico(btn)
    return btn
