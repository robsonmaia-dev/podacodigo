import os
from typing import Optional


PASTAS_LIXO_UNIVERSAL = {
    ".git", ".vs", ".vscode", ".idea", "node_modules", "bin", "obj",
    "dist", ".angular", "coverage", "packages", "debug", "release",
    "__pycache__", "build", ".venv", "venv", "env", "site-packages",
    ".pytest_cache", ".mypy_cache", ".tox", ".eggs",
}

EXTENSOES_BINARIAS = {
    ".exe", ".dll", ".so", ".dylib", ".bin", ".iso", ".zip", ".rar", ".7z",
    ".tar", ".gz", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".bmp",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".mp3", ".mp4",
    ".wav", ".avi", ".mov", ".ttf", ".otf", ".woff", ".woff2", ".db", ".sqlite",
    ".suo", ".user", ".pdb",
}


def obter_pastas_ignoradas(opcoes: Optional[dict] = None) -> set:
    if opcoes and opcoes.get("pastas_ignoradas"):
        return {str(p).strip().lower() for p in opcoes["pastas_ignoradas"] if str(p).strip()}
    return set(PASTAS_LIXO_UNIVERSAL)


def eh_arquivo_essencial(caminho_relativo: str, perfil: str, opcoes: Optional[dict] = None) -> bool:
    opcoes = opcoes or {}
    caminho_norm = caminho_relativo.replace("\\", "/").lower()
    partes = caminho_norm.split("/")
    diretorios = partes[:-1]
    nome_arquivo = partes[-1]
    _, ext = os.path.splitext(nome_arquivo)

    pastas_ignoradas = obter_pastas_ignoradas(opcoes)
    if any(pasta in diretorios for pasta in pastas_ignoradas):
        return False

    if ext in EXTENSOES_BINARIAS:
        return False

    incluir_designer = bool(opcoes.get("incluir_designer_cs", False))
    incluir_configs = bool(opcoes.get("incluir_configs_projeto", True))

    if perfil == "csharp":
        if (
            nome_arquivo.endswith(".g.cs")
            or nome_arquivo.endswith(".g.i.cs")
            or nome_arquivo.endswith(".assemblyattributes.cs")
            or nome_arquivo in ["assemblyinfo.cs", "project.assets.json"]
        ):
            return False

        if nome_arquivo.endswith(".designer.cs") and not incluir_designer:
            return False

        if ext in [".cs", ".rdlc", ".xaml"]:
            return True

        if incluir_configs and (
            nome_arquivo.endswith(".csproj")
            or nome_arquivo.endswith(".config")
            or (nome_arquivo.startswith("appsettings") and ext == ".json")
        ):
            return True

        return False

    if perfil == "angular":
        if (
            nome_arquivo.endswith(".spec.ts")
            or nome_arquivo.endswith(".test.ts")
            or nome_arquivo in ["polyfills.ts", "test.ts", "package-lock.json", "yarn.lock", "pnpm-lock.yaml"]
        ):
            return False

        if ext in [".ts", ".html", ".scss", ".css"]:
            return True

        if incluir_configs and nome_arquivo in ["angular.json", "tsconfig.json", "package.json"]:
            return True

        return False

    if perfil == "python":
        if (
            ext in [".pyc", ".pyo", ".pyd"]
            or nome_arquivo in ["poetry.lock", "pipfile.lock", "requirements-dev.txt"]
            or nome_arquivo.endswith("_pb2.py")
        ):
            return False

        if ext == ".py":
            return True

        if incluir_configs and nome_arquivo in ["requirements.txt", "pyproject.toml", "dockerfile", ".env.example"]:
            return True

        return False

    if nome_arquivo in ["package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "pipfile.lock"]:
        return False
    return True
