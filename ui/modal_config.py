import tkinter as tk
from tkinter import ttk
from typing import Callable

import config
from ui import tema


class ModalConfiguracoes(tk.Toplevel):
    def __init__(self, parent: tk.Tk, opcoes_atuais: dict, ao_salvar: Callable[[dict], None]):
        super().__init__(parent)
        self.title("Configurações de Otimização e Filtros")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        modo_tema = tema.normalizar_modo(opcoes_atuais.get("tema", config.CONFIG_PADRAO.get("tema", "escuro")))
        self.configure(bg=tema.obter_paleta(modo_tema)["fundo"])
        tema.aplicar_barra_titulo_escura(self, escuro=(modo_tema == "escuro"))

        self.ao_salvar = ao_salvar
        self.vars_bool = {}

        self._criar_variaveis(opcoes_atuais)
        self._criar_interface(opcoes_atuais)
        self._centralizar(parent)

        self.bind("<Escape>", lambda _e: self.destroy())

    def _criar_variaveis(self, opcoes: dict):
        chaves_bool = [
            "remover_comentarios",
            "remover_docstrings",
            "remover_usings_csharp",
            "remover_imports",
            "remover_regions",
            "remover_linhas_vazias",
            "remover_indentacao",
            "compactar_xml_html",
            "remover_timestamps_logs",
            "incluir_designer_cs",
            "incluir_configs_projeto",
            "buscar_ao_abrir",
            "incluir_arvore_topo",
        ]
        for chave in chaves_bool:
            padrao = bool(config.CONFIG_PADRAO.get(chave, False))
            self.vars_bool[chave] = tk.BooleanVar(value=bool(opcoes.get(chave, padrao)))

        pastas = opcoes.get("pastas_ignoradas", config.PASTAS_IGNORADAS_PADRAO)
        self.var_pastas = tk.StringVar(value=", ".join(pastas))
        self.var_tema = tk.StringVar(value=tema.normalizar_modo(opcoes.get("tema", config.CONFIG_PADRAO.get("tema", "escuro"))))

    def _criar_interface(self, _opcoes: dict):
        container = ttk.Frame(self, padding=14)
        container.pack(fill="both", expand=True)

        f_codigo = ttk.LabelFrame(container, text=" 1. Limpeza de Código (Segura) ", padding=10)
        f_codigo.pack(fill="x", pady=(0, 8))

        opcoes_codigo = [
            ("remover_comentarios", "Remover comentários comuns (//, /* */, #) preservando strings"),
            ("remover_docstrings", "Remover documentação XML / Docstrings (///, /** */, docstrings Python)"),
            ("remover_usings_csharp", "Remover diretivas 'using' de namespace no topo (C# — preserva 'using (...)' e 'using var')"),
            ("remover_imports", "Remover declarações 'import' / 'from ... import' no topo (Python / TypeScript)"),
            ("remover_regions", "Remover diretivas #region / #endregion (C#)"),
        ]
        for chave, texto in opcoes_codigo:
            ttk.Checkbutton(f_codigo, text=texto, variable=self.vars_bool[chave]).pack(anchor="w", pady=2)

        f_comp = ttk.LabelFrame(container, text=" 2. Compactação Visual e Logs ", padding=10)
        f_comp.pack(fill="x", pady=(0, 8))

        opcoes_comp = [
            ("remover_linhas_vazias", "Remover linhas em branco duplicadas e espaços no fim da linha"),
            ("remover_indentacao", "Remover indentação à esquerda (economia extra — ignora Python/YAML)"),
            ("compactar_xml_html", "Compactar tags XML / HTML / XAML (remover espaços entre > e <)"),
            ("remover_timestamps_logs", "Remover timestamps de início de linha (apenas .log / .txt)"),
        ]
        for chave, texto in opcoes_comp:
            ttk.Checkbutton(f_comp, text=texto, variable=self.vars_bool[chave]).pack(anchor="w", pady=2)

        f_filtros = ttk.LabelFrame(container, text=" 3. Filtros de Projeto e Comportamento ", padding=10)
        f_filtros.pack(fill="x", pady=(0, 10))

        opcoes_filtros = [
            ("incluir_designer_cs", "Incluir arquivos *.Designer.cs (C# WinForms)"),
            ("incluir_configs_projeto", "Incluir arquivos de projeto/configuração (*.csproj, appsettings*.json, package.json)"),
            ("incluir_arvore_topo", "Incluir árvore de arquivos selecionados no topo do texto consolidado"),
            ("buscar_ao_abrir", "Buscar arquivos automaticamente ao abrir o programa"),
        ]
        for chave, texto in opcoes_filtros:
            ttk.Checkbutton(f_filtros, text=texto, variable=self.vars_bool[chave]).pack(anchor="w", pady=2)

        f_tema = ttk.Frame(f_filtros)
        f_tema.pack(fill="x", pady=(6, 2))
        ttk.Label(f_tema, text="Tema da interface:").pack(side="left", padx=(0, 10))
        ttk.Radiobutton(f_tema, text="Escuro (Padrão)", variable=self.var_tema, value="escuro").pack(side="left", padx=(0, 10))
        ttk.Radiobutton(f_tema, text="Claro", variable=self.var_tema, value="claro").pack(side="left")

        ttk.Label(
            f_filtros,
            text="Pastas sempre ignoradas durante a busca (separadas por vírgula):",
        ).pack(anchor="w", pady=(8, 2))
        ttk.Entry(f_filtros, textvariable=self.var_pastas, width=78).pack(fill="x")

        f_botoes = ttk.Frame(container)
        f_botoes.pack(fill="x")

        ttk.Button(f_botoes, text="Restaurar Padrões", style="Sutil.TButton", command=self._restaurar_padroes).pack(side="left")
        ttk.Button(f_botoes, text="Cancelar", style="Sutil.TButton", command=self.destroy).pack(side="right", padx=(6, 0))
        ttk.Button(f_botoes, text="Salvar Configurações", style="Primario.TButton", command=self._salvar).pack(side="right")

    def _restaurar_padroes(self):
        for chave, var in self.vars_bool.items():
            var.set(bool(config.CONFIG_PADRAO.get(chave, False)))
        self.var_pastas.set(", ".join(config.PASTAS_IGNORADAS_PADRAO))
        self.var_tema.set(config.CONFIG_PADRAO.get("tema", "escuro"))

    def _salvar(self):
        novas = {chave: var.get() for chave, var in self.vars_bool.items()}
        novas["pastas_ignoradas"] = [
            p.strip() for p in self.var_pastas.get().split(",") if p.strip()
        ] or config.PASTAS_IGNORADAS_PADRAO.copy()
        novas["tema"] = self.var_tema.get()
        self.ao_salvar(novas)
        self.destroy()

    def _centralizar(self, parent: tk.Tk):
        self.update_idletasks()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        px = parent.winfo_rootx()
        py = parent.winfo_rooty()
        w = self.winfo_width()
        h = self.winfo_height()
        x = px + max(0, (pw - w) // 2)
        y = py + max(0, (ph - h) // 2)
        self.geometry(f"+{x}+{y}")
