import ctypes
import os
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import config
from core.processor import (
    abrir_arquivo_sistema,
    escanear_diretorio,
    executar_copia,
    executar_mesclagem,
    gerar_texto_mesclado,
)
from ui.modal_config import ModalConfiguracoes
from ui import tema


MARCA_CHECK = "☑"
MARCA_UNCHECK = "☐"
MARCA_PARCIAL = "◐"


def obter_caminho_recurso(caminho_relativo: str) -> Path:
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / caminho_relativo
    return Path(__file__).resolve().parent.parent / caminho_relativo


def _formatar_tamanho(tamanho_bytes: int) -> str:
    if tamanho_bytes < 1024:
        return f"{tamanho_bytes} B"
    if tamanho_bytes < 1024 * 1024:
        return f"{tamanho_bytes / 1024:.1f} KB"
    return f"{tamanho_bytes / (1024 * 1024):.2f} MB"


class AppUnificador(tk.Tk):
    def __init__(self):
        if sys.platform == "win32":
            try:
                meu_app_id = "robsonmaia.podacodigo.app.1.0"
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(meu_app_id)
            except Exception:
                pass

        self.conf = config.carregar_configuracoes()

        super().__init__()
        self.title("Poda Código — Contexto enxuto para IA")
        self.geometry("1040x840")
        self.minsize(900, 660)
        tema.aplicar_barra_titulo_escura(self, escuro=(self.conf.get("tema", "escuro") == "escuro"))

        caminho_ico = obter_caminho_recurso("icon/icone.ico")
        caminho_png = obter_caminho_recurso("icon/icone.png")

        if caminho_ico.exists() and sys.platform == "win32":
            self.iconbitmap(default=str(caminho_ico))
        elif caminho_png.exists():
            self._icone_app_img = tk.PhotoImage(file=str(caminho_png))
            self.iconphoto(True, self._icone_app_img)

        self.var_perfil = tk.StringVar(value=self.conf["perfil"])
        self.var_modo = tk.StringVar(value=self.conf["modo"])
        self.var_filtro_arquivo = tk.StringVar()
        self.ultimo_arquivo = self.conf.get("ultimo_arquivo", "")

        self.arquivos_analisados = []
        self.ext_vars = {}
        self.estado_arquivos = {}
        self.tree_item_meta = {}
        self.pasta_para_iid = {}

        self.criar_widgets()
        self.protocol("WM_DELETE_WINDOW", self.ao_fechar)

        if self.conf.get("buscar_ao_abrir", True) and os.path.isdir(self.txt_raiz.get().strip()):
            self.after(100, self.analisar_arquivos)

    def _criar_cabecalho_marca(self):
        cabecalho = ttk.Frame(self, padding=(15, 10, 15, 4))
        cabecalho.pack(fill="x")

        self._frame_marca = ttk.Frame(cabecalho)
        self._frame_marca.pack(side="left")

        self._lbl_lockup = tk.Label(self._frame_marca, bd=0, highlightthickness=0)
        self._lbl_marca_robson = tk.Label(
            self._frame_marca, text="robson", font=("Segoe UI", 12, "bold"), bd=0
        )
        self._lbl_marca_maia = tk.Label(
            self._frame_marca, text="maia-dev", font=("Segoe UI", 12, "bold"), bd=0
        )

        f_direita = ttk.Frame(cabecalho)
        f_direita.pack(side="right")

        self.btn_tema = tema.criar_botao_sutil(
            f_direita,
            text="☀ Modo Claro",
            command=self.alternar_tema,
            padx=10,
            pady=4,
        )
        self.btn_tema.pack(side="right", padx=(14, 0))

        f_titulo = ttk.Frame(f_direita)
        f_titulo.pack(side="right")
        ttk.Label(f_titulo, text="Poda Código", style="TituloApp.TLabel").pack(anchor="e")
        ttk.Label(f_titulo, text="Contexto enxuto para IA", style="Secundario.TLabel").pack(anchor="e")

        self._divisor_header = tk.Frame(self, height=1)
        self._divisor_header.pack(fill="x", padx=15, pady=(2, 4))

    def _atualizar_logo_cabecalho(self, modo: str, paleta: dict):
        nome_lockup = "icon/lockup_claro.png" if modo == "claro" else "icon/lockup_escuro.png"
        caminho_lockup = obter_caminho_recurso(nome_lockup)
        if caminho_lockup.exists():
            self._lbl_marca_robson.pack_forget()
            self._lbl_marca_maia.pack_forget()
            self._logo_lockup_img = tk.PhotoImage(file=str(caminho_lockup))
            self._lbl_lockup.configure(image=self._logo_lockup_img, bg=paleta["fundo"])
            self._lbl_lockup.pack(side="left")
        else:
            self._lbl_lockup.pack_forget()
            self._lbl_marca_robson.configure(bg=paleta["fundo"], fg=paleta["texto"])
            self._lbl_marca_maia.configure(bg=paleta["fundo"], fg=paleta["primaria"])
            self._lbl_marca_robson.pack(side="left")
            self._lbl_marca_maia.pack(side="left")

    def alternar_tema(self):
        atual = tema.normalizar_modo(self.conf.get("tema", "escuro"))
        self.conf["tema"] = "claro" if atual == "escuro" else "escuro"
        self.salvar_estado()
        self.aplicar_tema_atual()

    def aplicar_tema_atual(self):
        modo = tema.normalizar_modo(self.conf.get("tema", "escuro"))
        paleta = tema.configurar_estilo_ttk(self, modo)
        tema.aplicar_barra_titulo_escura(self, escuro=(modo == "escuro"))
        self._atualizar_logo_cabecalho(modo, paleta)
        self._divisor_header.configure(bg=paleta["borda"])
        self.canvas_ext.configure(bg=paleta["fundo"])
        self.btn_tema.configure(text="🌙 Modo Escuro" if modo == "claro" else "☀ Modo Claro")
        for btn in (
            self.btn_tema,
            self.btn_analisar,
            self.btn_clipboard,
            self.btn_executar,
            self.btn_abrir,
        ):
            tema.aplicar_estilo_botao(btn, modo)

    def criar_widgets(self):
        tema.configurar_estilo_ttk(self, self.conf.get("tema", "escuro"))
        self._criar_cabecalho_marca()

        frame_origem = ttk.LabelFrame(self, text=" 1. Projeto e Tipo de Código ", padding=10)
        frame_origem.pack(fill="x", padx=15, pady=5)

        f_linha_raiz = ttk.Frame(frame_origem)
        f_linha_raiz.pack(fill="x")
        ttk.Label(f_linha_raiz, text="Pasta Raiz:").pack(side="left", padx=(0, 5))

        self.txt_raiz = ttk.Entry(f_linha_raiz)
        self.txt_raiz.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.txt_raiz.insert(0, self.conf["diretorio_raiz"])

        ttk.Button(f_linha_raiz, text="Procurar...", command=self.selecionar_pasta).pack(side="right")

        f_perfil = ttk.Frame(frame_origem)
        f_perfil.pack(fill="x", pady=(8, 2))
        ttk.Label(f_perfil, text="Filtrar Apenas Essenciais de:", font=("Segoe UI", 9, "bold")).pack(
            side="left", padx=(0, 10)
        )

        perfis = [
            ("C# (.cs/.xaml/.csproj)", "csharp"),
            ("Angular (Sem spec/test/lock)", "angular"),
            ("Python (Sem venv/cache)", "python"),
            ("Geral / Todos (.txt, .iss, scripts, etc.)", "geral"),
        ]
        for texto, valor in perfis:
            ttk.Radiobutton(
                f_perfil,
                text=texto,
                variable=self.var_perfil,
                value=valor,
                command=self.analisar_arquivos,
            ).pack(side="left", padx=6)

        self.btn_analisar = tema.criar_botao_secundario(
            frame_origem,
            text="🔍 Buscar Arquivos",
            command=self.analisar_arquivos,
            padx=12,
            pady=4,
        )
        self.btn_analisar.pack(anchor="e", pady=(5, 0))

        frame_meio = ttk.Frame(self)
        frame_meio.pack(fill="both", expand=True, padx=15, pady=5)

        self.frame_ext = ttk.LabelFrame(frame_meio, text="Extensões", padding=5, width=175)
        self.frame_ext.pack(side="left", fill="y", padx=(0, 10))
        self.frame_ext.pack_propagate(False)

        self.canvas_ext = tk.Canvas(self.frame_ext, borderwidth=0, highlightthickness=0, bg=tema.obter_paleta(self.conf.get("tema", "escuro"))["fundo"])
        self.sb_ext = ttk.Scrollbar(self.frame_ext, orient="vertical", command=self.canvas_ext.yview)
        self.frame_ext_scroll = ttk.Frame(self.canvas_ext)

        self.canvas_ext.create_window((0, 0), window=self.frame_ext_scroll, anchor="nw")
        self.canvas_ext.configure(yscrollcommand=self.sb_ext.set)
        self.sb_ext.pack(side="right", fill="y")
        self.canvas_ext.pack(side="left", fill="both", expand=True)
        self.frame_ext_scroll.bind(
            "<Configure>",
            lambda _e: self.canvas_ext.configure(scrollregion=self.canvas_ext.bbox("all")),
        )

        frame_tabela = ttk.LabelFrame(frame_meio, text=" 2. Arquivos Identificados ", padding=10)
        frame_tabela.pack(side="right", fill="both", expand=True)

        f_acoes_tabela = ttk.Frame(frame_tabela)
        f_acoes_tabela.pack(fill="x", pady=(0, 6))
        ttk.Button(f_acoes_tabela, text="Selecionar Todos", command=self.selecionar_todos).pack(side="left", padx=2)
        ttk.Button(f_acoes_tabela, text="Limpar Seleção", command=self.desmarcar_todos).pack(side="left", padx=2)
        ttk.Button(f_acoes_tabela, text="Expandir Tudo", command=self.expandir_tudo).pack(side="left", padx=(10, 2))
        ttk.Button(f_acoes_tabela, text="Recolher Tudo", command=self.recolher_tudo).pack(side="left", padx=2)

        self.lbl_contagem = ttk.Label(f_acoes_tabela, text="0 selecionados")
        self.lbl_contagem.pack(side="right", padx=5)

        f_busca_arvore = ttk.Frame(frame_tabela)
        f_busca_arvore.pack(fill="x", pady=(0, 6))
        ttk.Label(f_busca_arvore, text="Filtrar estrutura:").pack(side="left", padx=(0, 6))
        ent_filtro = ttk.Entry(f_busca_arvore, textvariable=self.var_filtro_arquivo)
        ent_filtro.pack(side="left", fill="x", expand=True)
        self.var_filtro_arquivo.trace_add("write", lambda *_args: self.popular_arvore())

        cols = ("ext", "tamanho")
        self.tree = ttk.Treeview(frame_tabela, columns=cols, show="tree headings", selectmode="browse")
        self.tree.heading("#0", text="Estrutura (Clique no item ou Espaço para marcar/desmarcar)")
        self.tree.heading("ext", text="Extensão")
        self.tree.heading("tamanho", text="Tamanho")
        self.tree.column("#0", width=500, minwidth=260)
        self.tree.column("ext", width=90, anchor="center", stretch=False)
        self.tree.column("tamanho", width=90, anchor="e", stretch=False)

        sb_tree = ttk.Scrollbar(frame_tabela, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb_tree.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb_tree.pack(side="right", fill="y")

        self.tree.bind("<Button-1>", self._ao_clicar_arvore)
        self.tree.bind("<space>", self._ao_pressionar_espaco)

        frame_opcoes = ttk.LabelFrame(self, text=" 3. Otimização de Tokens e Saída ", padding=10)
        frame_opcoes.pack(fill="x", padx=15, pady=5)

        f_linha_opcoes = ttk.Frame(frame_opcoes)
        f_linha_opcoes.pack(fill="x")

        ttk.Radiobutton(
            f_linha_opcoes,
            text="Mesclar em arquivo único .txt",
            variable=self.var_modo,
            value="mesclar",
            command=self.atualizar_label_botao,
        ).pack(side="left", padx=(0, 10))
        ttk.Radiobutton(
            f_linha_opcoes,
            text="Copiar individualmente (.txt)",
            variable=self.var_modo,
            value="copiar",
            command=self.atualizar_label_botao,
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            f_linha_opcoes,
            text="⚙ Configurações...",
            command=self.abrir_configuracoes,
        ).pack(side="right")

        self.lbl_resumo_config = ttk.Label(frame_opcoes, text="", foreground="#475569")
        self.lbl_resumo_config.pack(anchor="w", pady=(6, 0))
        self.atualizar_resumo_config()

        f_botoes = ttk.Frame(self)
        f_botoes.pack(fill="x", padx=15, pady=(5, 12))

        self.btn_clipboard = tema.criar_botao_primario(
            f_botoes,
            text="📋 Gerar e Copiar para Área de Transferência (Clipboard)",
            command=self.copiar_para_clipboard,
            font=("Segoe UI", 10, "bold"),
            pady=6,
        )
        self.btn_clipboard.pack(fill="x", pady=(0, 4))

        self.btn_executar = tema.criar_botao_secundario(
            f_botoes,
            text="Mesclar Selecionados e Salvar...",
            command=self.processar,
            font=("Segoe UI", 10, "bold"),
            pady=6,
        )
        self.btn_executar.pack(fill="x", pady=(0, 4))

        self.btn_abrir = tema.criar_botao_secundario(
            f_botoes,
            text="📄 Abrir Último Arquivo Gerado",
            command=self.abrir_arquivo,
            font=("Segoe UI", 9, "bold"),
            pady=5,
            state=tk.NORMAL if (self.ultimo_arquivo and os.path.exists(self.ultimo_arquivo)) else tk.DISABLED,
        )
        self.btn_abrir.pack(fill="x")

        self.atualizar_label_botao()

    def atualizar_resumo_config(self):
        ativos = []
        if self.conf.get("remover_comentarios"):
            ativos.append("Comentários")
        if self.conf.get("remover_docstrings"):
            ativos.append("Docs/XML")
        if self.conf.get("remover_usings_csharp"):
            ativos.append("Usings(C#)")
        if self.conf.get("remover_imports"):
            ativos.append("Imports")
        if self.conf.get("remover_regions"):
            ativos.append("#regions")
        if self.conf.get("remover_linhas_vazias"):
            ativos.append("Linhas vazias")
        if self.conf.get("remover_indentacao"):
            ativos.append("Sem indentação")
        if self.conf.get("compactar_xml_html"):
            ativos.append("Compactar XML/HTML")
        if self.conf.get("remover_timestamps_logs"):
            ativos.append("Timestamps(Logs)")
        if self.conf.get("incluir_arvore_topo"):
            ativos.append("Árvore no topo")

        designer = "Incluindo *.Designer.cs" if self.conf.get("incluir_designer_cs") else "Ignorando *.Designer.cs"
        resumo = ", ".join(ativos) if ativos else "Nenhuma remoção ativa"
        self.lbl_resumo_config.config(text=f"Regras ativas: {resumo} | {designer}")

    def abrir_configuracoes(self):
        ModalConfiguracoes(self, self.conf, self._aplicar_novas_configuracoes)

    def _aplicar_novas_configuracoes(self, novas: dict):
        chaves_filtro = ("incluir_designer_cs", "incluir_configs_projeto", "pastas_ignoradas")
        precisa_rebuscar = any(self.conf.get(k) != novas.get(k) for k in chaves_filtro)

        tema_mudou = self.conf.get("tema") != novas.get("tema")
        self.conf.update(novas)
        self.salvar_estado()
        self.atualizar_resumo_config()
        if tema_mudou:
            self.aplicar_tema_atual()

        if precisa_rebuscar and os.path.isdir(self.txt_raiz.get().strip()):
            self.analisar_arquivos()

    def selecionar_pasta(self):
        caminho = filedialog.askdirectory(initialdir=self.txt_raiz.get() or os.getcwd())
        if caminho:
            self.txt_raiz.delete(0, tk.END)
            self.txt_raiz.insert(0, os.path.normpath(caminho))
            self.analisar_arquivos()

    def analisar_arquivos(self):
        raiz = self.txt_raiz.get().strip()
        if not raiz or not os.path.isdir(raiz):
            return

        self.arquivos_analisados, exts = escanear_diretorio(raiz, self.var_perfil.get(), self.conf)
        self.estado_arquivos = {arq["caminho"]: True for arq in self.arquivos_analisados}
        self.atualizar_extensoes(exts)
        self.popular_arvore()

    def atualizar_extensoes(self, extensoes):
        for w in self.frame_ext_scroll.winfo_children():
            w.destroy()
        self.ext_vars.clear()

        btn_todos = ttk.Button(self.frame_ext_scroll, text="Todos/Nenhum", command=self.alternar_extensoes)
        btn_todos.pack(fill="x", padx=2, pady=2)

        for ext in sorted(extensoes):
            var = tk.BooleanVar(value=True)
            self.ext_vars[ext] = var
            ttk.Checkbutton(
                self.frame_ext_scroll,
                text=ext,
                variable=var,
                command=self.popular_arvore,
            ).pack(fill="x", padx=4, pady=1)

    def alternar_extensoes(self):
        if not self.ext_vars:
            return
        novo = not all(v.get() for v in self.ext_vars.values())
        for v in self.ext_vars.values():
            v.set(novo)
        self.popular_arvore()

    def popular_arvore(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        self.tree_item_meta.clear()
        self.pasta_para_iid.clear()

        ativas = {ext for ext, v in self.ext_vars.items() if v.get()}
        filtro = self.var_filtro_arquivo.get().strip().lower()

        arquivos_filtrados = [
            arq for arq in self.arquivos_analisados
            if arq["ext"] in ativas and (not filtro or filtro in arq["caminho"].lower())
        ]

        raiz_arvore = {"pastas": {}, "arquivos": []}
        for arq in arquivos_filtrados:
            partes = arq["caminho"].replace("\\", "/").split("/")
            atual = raiz_arvore
            for pasta in partes[:-1]:
                atual = atual["pastas"].setdefault(pasta, {"pastas": {}, "arquivos": []})
            atual["arquivos"].append(arq)

        def _inserir_nodo(nodo: dict, parent_iid: str = "", caminho_pasta: str = ""):
            for nome_pasta in sorted(nodo["pastas"].keys(), key=str.lower):
                sub_caminho = f"{caminho_pasta}/{nome_pasta}" if caminho_pasta else nome_pasta
                iid_pasta = self.tree.insert(parent_iid, "end", text=f"{MARCA_CHECK} {nome_pasta}", open=True)
                self.tree_item_meta[iid_pasta] = {
                    "tipo": "pasta",
                    "nome": nome_pasta,
                    "caminho_pasta": sub_caminho,
                    "arquivos_descendentes": [],
                }
                self.pasta_para_iid[sub_caminho] = iid_pasta
                descendentes = _inserir_nodo(nodo["pastas"][nome_pasta], iid_pasta, sub_caminho)
                self.tree_item_meta[iid_pasta]["arquivos_descendentes"] = descendentes

            arquivos_locais = []
            for arq in sorted(nodo["arquivos"], key=lambda a: a["nome"].lower()):
                marcado = self.estado_arquivos.get(arq["caminho"], True)
                marca = MARCA_CHECK if marcado else MARCA_UNCHECK
                iid_arq = self.tree.insert(
                    parent_iid,
                    "end",
                    text=f"{marca} {arq['nome']}",
                    values=(arq["ext"], _formatar_tamanho(arq["tamanho"])),
                )
                self.tree_item_meta[iid_arq] = {
                    "tipo": "arquivo",
                    "nome": arq["nome"],
                    "caminho": arq["caminho"],
                }
                arquivos_locais.append(arq["caminho"])

            todos = []
            for nome_pasta in nodo["pastas"]:
                sub_caminho = f"{caminho_pasta}/{nome_pasta}" if caminho_pasta else nome_pasta
                todos.extend(self.tree_item_meta[self.pasta_para_iid[sub_caminho]]["arquivos_descendentes"])
            todos.extend(arquivos_locais)
            return todos

        _inserir_nodo(raiz_arvore)
        self._atualizar_estados_pastas()
        self._atualizar_contagem()

    def _atualizar_estados_pastas(self):
        for iid, meta in self.tree_item_meta.items():
            if meta["tipo"] == "pasta":
                desc = meta["arquivos_descendentes"]
                marcados = sum(1 for c in desc if self.estado_arquivos.get(c, False))
                if marcados == 0:
                    marca = MARCA_UNCHECK
                elif marcados == len(desc):
                    marca = MARCA_CHECK
                else:
                    marca = MARCA_PARCIAL
                self.tree.item(iid, text=f"{marca} {meta['nome']}")

    def _atualizar_contagem(self):
        ativas = {ext for ext, v in self.ext_vars.items() if v.get()}
        elegiveis = [a for a in self.arquivos_analisados if a["ext"] in ativas]
        selecionados = [a for a in elegiveis if self.estado_arquivos.get(a["caminho"], False)]
        bytes_sel = sum(a.get("tamanho", 0) for a in selecionados)
        tokens_est = bytes_sel // 4
        self.lbl_contagem.config(
            text=f"{len(selecionados)}/{len(elegiveis)} selecionados (~{tokens_est:,} tokens)"
        )

    def _alternar_item(self, iid: str):
        meta = self.tree_item_meta.get(iid)
        if not meta:
            return

        if meta["tipo"] == "arquivo":
            caminho = meta["caminho"]
            novo_estado = not self.estado_arquivos.get(caminho, False)
            self.estado_arquivos[caminho] = novo_estado
            marca = MARCA_CHECK if novo_estado else MARCA_UNCHECK
            self.tree.item(iid, text=f"{marca} {meta['nome']}")
        else:
            desc = meta["arquivos_descendentes"]
            if not desc:
                return
            todos_marcados = all(self.estado_arquivos.get(c, False) for c in desc)
            novo_estado = not todos_marcados
            for c in desc:
                self.estado_arquivos[c] = novo_estado
            self._atualizar_texto_arvore_recursivo(iid)

        self._atualizar_estados_pastas()
        self._atualizar_contagem()

    def _atualizar_texto_arvore_recursivo(self, iid: str):
        meta = self.tree_item_meta.get(iid)
        if not meta:
            return
        if meta["tipo"] == "arquivo":
            marca = MARCA_CHECK if self.estado_arquivos.get(meta["caminho"], False) else MARCA_UNCHECK
            self.tree.item(iid, text=f"{marca} {meta['nome']}")
        else:
            for filho in self.tree.get_children(iid):
                self._atualizar_texto_arvore_recursivo(filho)

    def _ao_clicar_arvore(self, event):
        regiao = self.tree.identify_region(event.x, event.y)
        elemento = self.tree.identify_element(event.x, event.y)
        iid = self.tree.identify_row(event.y)

        if not iid or regiao not in ("tree", "cell") or "indicator" in elemento:
            return

        self._alternar_item(iid)

    def _ao_pressionar_espaco(self, _event):
        selecao = self.tree.selection()
        if selecao:
            self._alternar_item(selecao[0])
        return "break"

    def selecionar_todos(self):
        for meta in self.tree_item_meta.values():
            if meta["tipo"] == "arquivo":
                self.estado_arquivos[meta["caminho"]] = True
                self._atualizar_texto_item_arquivo(meta["caminho"])
        self._atualizar_estados_pastas()
        self._atualizar_contagem()

    def desmarcar_todos(self):
        for meta in self.tree_item_meta.values():
            if meta["tipo"] == "arquivo":
                self.estado_arquivos[meta["caminho"]] = False
                self._atualizar_texto_item_arquivo(meta["caminho"])
        self._atualizar_estados_pastas()
        self._atualizar_contagem()

    def _atualizar_texto_item_arquivo(self, caminho: str):
        for iid, meta in self.tree_item_meta.items():
            if meta.get("caminho") == caminho:
                marca = MARCA_CHECK if self.estado_arquivos.get(caminho, False) else MARCA_UNCHECK
                self.tree.item(iid, text=f"{marca} {meta['nome']}")
                break

    def expandir_tudo(self):
        def _expandir(parent=""):
            for iid in self.tree.get_children(parent):
                self.tree.item(iid, open=True)
                _expandir(iid)

        _expandir()

    def recolher_tudo(self):
        def _recolher(parent=""):
            for iid in self.tree.get_children(parent):
                self.tree.item(iid, open=False)
                _recolher(iid)

        _recolher()

    def atualizar_label_botao(self):
        if self.var_modo.get() == "mesclar":
            self.btn_executar.config(text="Mesclar Selecionados e Salvar em Arquivo...")
        else:
            self.btn_executar.config(text="Copiar Selecionados para Pasta Destino...")

    def obter_selecionados(self):
        ativas = {ext for ext, v in self.ext_vars.items() if v.get()}
        return [
            arq["caminho"]
            for arq in self.arquivos_analisados
            if arq["ext"] in ativas and self.estado_arquivos.get(arq["caminho"], False)
        ]

    def copiar_para_clipboard(self):
        raiz = self.txt_raiz.get().strip()
        selecionados = self.obter_selecionados()

        if not selecionados:
            messagebox.showwarning("Aviso", "Nenhum arquivo selecionado na estrutura.")
            return

        texto_final, total, orig, otim = gerar_texto_mesclado(raiz, selecionados, self.conf)

        self.clipboard_clear()
        self.clipboard_append(texto_final)
        self.update()
        self.salvar_estado()

        pct = ((orig - otim) / orig * 100) if orig > 0 else 0
        tokens = max(0, (orig - otim) // 4)
        messagebox.showinfo(
            "Copiado com Sucesso!",
            f"{total} arquivos consolidados e copiados para a Área de Transferência!\n\n"
            f"Tamanho gerado: {len(texto_final):,} caracteres\n"
            f"Economia obtida: {pct:.1f}% (~{tokens:,} tokens economizados).\n\n"
            f"Basta dar Ctrl+V no chat da IA!",
        )

    def processar(self):
        raiz = self.txt_raiz.get().strip()
        selecionados = self.obter_selecionados()

        if not selecionados:
            messagebox.showwarning("Aviso", "Nenhum arquivo selecionado.")
            return

        if self.var_modo.get() == "mesclar":
            destino = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Texto", "*.txt")])
            if not destino:
                return

            total, orig, otim = executar_mesclagem(raiz, selecionados, destino, self.conf)
            self.ultimo_arquivo = destino
            self.btn_abrir.config(state=tk.NORMAL)
            self.salvar_estado()

            pct = ((orig - otim) / orig * 100) if orig > 0 else 0
            tokens = max(0, (orig - otim) // 4)
            messagebox.showinfo("Sucesso", f"{total} arquivos mesclados!\nEconomia: {pct:.1f}% (~{tokens:,} tokens salvos).")
        else:
            pasta = filedialog.askdirectory()
            if not pasta:
                return
            total = executar_copia(raiz, selecionados, pasta, self.conf)
            self.salvar_estado()
            messagebox.showinfo("Sucesso", f"{total} arquivos copiados para:\n{pasta}")

    def abrir_arquivo(self):
        if not abrir_arquivo_sistema(self.ultimo_arquivo):
            messagebox.showwarning("Aviso", "Arquivo gerado não foi encontrado.")

    def salvar_estado(self):
        self.conf.update({
            "diretorio_raiz": self.txt_raiz.get().strip(),
            "perfil": self.var_perfil.get(),
            "modo": self.var_modo.get(),
            "ultimo_arquivo": self.ultimo_arquivo,
        })
        config.salvar_configuracoes(self.conf)

    def ao_fechar(self):
        self.salvar_estado()
        self.destroy()
