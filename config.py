import json
import sys
from pathlib import Path


def obter_caminho_config() -> Path:
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).resolve().parent
    else:
        base = Path(__file__).resolve().parent
    return base / "config_podacodigo.json"


CONFIG_FILE = obter_caminho_config()

PASTAS_IGNORADAS_PADRAO = [
    ".git", ".vs", ".vscode", ".idea", "node_modules", "bin", "obj",
    "dist", ".angular", "coverage", "packages", "debug", "release",
    "__pycache__", "build", ".venv", "venv", "env", "site-packages",
    ".pytest_cache", ".mypy_cache", ".tox", ".eggs",
]

CONFIG_PADRAO = {
    "diretorio_raiz": "",
    "perfil": "csharp",
    "modo": "mesclar",
    "tema": "escuro",
    "ultimo_arquivo": "",
    "buscar_ao_abrir": True,
    "incluir_arvore_topo": True,
    "remover_comentarios": True,
    "remover_docstrings": True,
    "remover_usings_csharp": True,
    "remover_imports": False,
    "remover_regions": False,
    "remover_linhas_vazias": True,
    "remover_indentacao": False,
    "compactar_xml_html": True,
    "remover_timestamps_logs": True,
    "incluir_designer_cs": False,
    "incluir_configs_projeto": True,
    "pastas_ignoradas": PASTAS_IGNORADAS_PADRAO.copy(),
}


def _migrar_chaves_legadas(dados: dict) -> dict:
    migrado = dict(dados)

    if "otimizar" in migrado:
        otim = bool(migrado.pop("otimizar"))
        migrado.setdefault("remover_comentarios", otim)
        migrado.setdefault("remover_docstrings", otim)
        migrado.setdefault("remover_linhas_vazias", otim)
        migrado.setdefault("compactar_xml_html", otim)

    if "remover_usings" in migrado:
        migrado.setdefault("remover_usings_csharp", bool(migrado.pop("remover_usings")))

    if "remover_timestamps" in migrado:
        migrado.setdefault("remover_timestamps_logs", bool(migrado.pop("remover_timestamps")))

    pastas = migrado.get("pastas_ignoradas")
    if isinstance(pastas, str):
        migrado["pastas_ignoradas"] = [p.strip() for p in pastas.split(",") if p.strip()]
    elif not isinstance(pastas, list):
        migrado["pastas_ignoradas"] = PASTAS_IGNORADAS_PADRAO.copy()

    return migrado


def carregar_configuracoes() -> dict:
    if not CONFIG_FILE.exists():
        return {**CONFIG_PADRAO, "pastas_ignoradas": PASTAS_IGNORADAS_PADRAO.copy()}
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            dados = json.load(f)
        dados = _migrar_chaves_legadas(dados if isinstance(dados, dict) else {})
        resultado = {**CONFIG_PADRAO, **dados}
        if not resultado.get("pastas_ignoradas"):
            resultado["pastas_ignoradas"] = PASTAS_IGNORADAS_PADRAO.copy()
        return resultado
    except Exception:
        return {**CONFIG_PADRAO, "pastas_ignoradas": PASTAS_IGNORADAS_PADRAO.copy()}


def salvar_configuracoes(dados: dict):
    try:
        completo = {**CONFIG_PADRAO, **dados}
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(completo, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Erro ao salvar configurações: {e}")
