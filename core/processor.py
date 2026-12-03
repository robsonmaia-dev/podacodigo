import os
import subprocess
import sys
from typing import Dict, List, Optional, Tuple
from core.filters import eh_arquivo_essencial, obter_pastas_ignoradas
from core.optimizer import otimizar_conteudo


def ler_arquivo(caminho_completo: str) -> str:
    for enc in ["utf-8", "latin-1", "cp1252"]:
        try:
            with open(caminho_completo, "r", encoding=enc) as f:
                return f.read()
        except (UnicodeDecodeError, Exception):
            continue
    with open(caminho_completo, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def escanear_diretorio(
    diretorio_raiz: str,
    perfil: str,
    opcoes: Optional[dict] = None,
) -> Tuple[List[Dict], set]:
    opcoes = opcoes or {}
    pastas_ignoradas = obter_pastas_ignoradas(opcoes)
    arquivos = []
    extensoes = set()

    for root_dir, dirs, files in os.walk(diretorio_raiz):
        dirs[:] = sorted(d for d in dirs if d.lower() not in pastas_ignoradas)

        for f in sorted(files):
            caminho_abs = os.path.join(root_dir, f)
            caminho_rel = os.path.relpath(caminho_abs, diretorio_raiz)

            if eh_arquivo_essencial(caminho_rel, perfil, opcoes):
                _, ext = os.path.splitext(f)
                ext = ext.lower() if ext else "(Sem Extensão)"
                try:
                    tamanho = os.path.getsize(caminho_abs)
                except OSError:
                    tamanho = 0
                extensoes.add(ext)
                arquivos.append({
                    "nome": f,
                    "ext": ext,
                    "caminho": caminho_rel,
                    "tamanho": tamanho,
                })

    return arquivos, extensoes


def gerar_arvore_ascii(arquivos_rel: List[str]) -> str:
    arvore: dict = {}
    for rel in arquivos_rel:
        partes = rel.replace("\\", "/").split("/")
        atual = arvore
        for parte in partes:
            atual = atual.setdefault(parte, {})

    linhas = ["=== ESTRUTURA DOS ARQUIVOS SELECIONADOS ==="]

    def _percorrer(nodo: dict, prefixo: str = ""):
        itens = sorted(nodo.items(), key=lambda kv: (len(kv[1]) == 0, kv[0].lower()))
        total = len(itens)
        for idx, (nome, filhos) in enumerate(itens):
            eh_ultimo = idx == total - 1
            conector = "└── " if eh_ultimo else "├── "
            sufixo = "/" if filhos else ""
            linhas.append(f"{prefixo}{conector}{nome}{sufixo}")
            if filhos:
                extensao = "    " if eh_ultimo else "│   "
                _percorrer(filhos, prefixo + extensao)

    _percorrer(arvore)
    return "\n".join(linhas)


def gerar_texto_mesclado(
    raiz: str,
    arquivos_rel: List[str],
    opcoes: Optional[dict] = None,
) -> Tuple[str, int, int, int]:
    opcoes = opcoes or {}
    chars_originais = 0
    chars_otimizados = 0
    sucessos = 0
    partes = ["=== PROJETO CONSOLIDADO PARA IA ===\n\n"]

    if opcoes.get("incluir_arvore_topo", True) and arquivos_rel:
        partes.append(gerar_arvore_ascii(arquivos_rel) + "\n\n")

    for rel_path in arquivos_rel:
        caminho_abs = os.path.join(raiz, rel_path)
        if not os.path.isfile(caminho_abs):
            continue

        conteudo = ler_arquivo(caminho_abs)
        chars_originais += len(conteudo)

        _, ext = os.path.splitext(rel_path)
        conteudo = otimizar_conteudo(conteudo, ext, opcoes)

        chars_otimizados += len(conteudo)

        partes.append("\n// " + "=" * 50 + "\n")
        partes.append(f"// ARQUIVO: {rel_path}\n")
        partes.append("// " + "=" * 50 + "\n\n")
        partes.append(conteudo + "\n")
        sucessos += 1

    return "".join(partes), sucessos, chars_originais, chars_otimizados


def executar_mesclagem(
    raiz: str,
    arquivos_rel: List[str],
    destino: str,
    opcoes: Optional[dict] = None,
) -> Tuple[int, int, int]:
    texto_final, sucessos, orig, otim = gerar_texto_mesclado(raiz, arquivos_rel, opcoes)
    with open(destino, "w", encoding="utf-8") as out:
        out.write(texto_final)
    return sucessos, orig, otim


def executar_copia(
    raiz: str,
    arquivos_rel: List[str],
    pasta_destino: str,
    opcoes: Optional[dict] = None,
) -> int:
    opcoes = opcoes or {}
    sucessos = 0
    for rel_path in arquivos_rel:
        caminho_abs = os.path.join(raiz, rel_path)
        if not os.path.isfile(caminho_abs):
            continue

        conteudo = ler_arquivo(caminho_abs)
        _, ext = os.path.splitext(rel_path)
        conteudo = otimizar_conteudo(conteudo, ext, opcoes)

        nome_base = os.path.splitext(os.path.basename(rel_path))[0]
        destino_final = os.path.join(pasta_destino, f"{nome_base}.txt")

        idx = 1
        while os.path.exists(destino_final):
            destino_final = os.path.join(pasta_destino, f"{nome_base}_{idx}.txt")
            idx += 1

        with open(destino_final, "w", encoding="utf-8") as f:
            f.write(conteudo)
        sucessos += 1

    return sucessos


def abrir_arquivo_sistema(caminho: str) -> bool:
    if not caminho or not os.path.exists(caminho):
        return False
    if sys.platform == "win32":
        os.startfile(caminho)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", caminho])
    else:
        subprocess.Popen(["xdg-open", caminho])
    return True
