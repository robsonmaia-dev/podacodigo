import re
from typing import Optional


EXT_FAMILIA_C = {".ts", ".js", ".cs", ".scss", ".css", ".java", ".cpp", ".c", ".dart"}
EXT_MARKUP = {".html", ".xml", ".rdlc", ".xaml", ".svg"}
EXT_LOGS = {".log", ".txt", ""}
EXT_INDENT_SENSIVEL = {".py", ".yaml", ".yml"}

PADRAO_FAMILIA_C = re.compile(
    r"(?P<str>"
    r'"{3,}[\s\S]*?"{3,}'
    r'|(?:\$@|@\$|@)"(?:""|[^"])*"'
    r'|\$?"(?:\\.|[^"\\\r\n])*"'
    r"|\x27(?:\\.|[^\x27\\\r\n])*\x27"
    r"|`(?:\\.|[^`\\])*`"
    r")"
    r"|(?P<doc>///[^\r\n]*|/\*\*[\s\S]*?\*/)"
    r"|(?P<comment>//[^\r\n]*|/\*[\s\S]*?\*/)"
)

PADRAO_PYTHON = re.compile(
    r'(?P<tripla>[rRuUfFbB]{0,2}(?:"""[\s\S]*?"""|\x27{3}[\s\S]*?\x27{3}))'
    r'|(?P<str>[rRuUfFbB]{0,2}(?:"(?:\\.|[^"\\\r\n])*"|\x27(?:\\.|[^\x27\\\r\n])*\x27))'
    r"|(?P<comment>#[^\r\n]*)"
)

PADRAO_SHELL_YAML = re.compile(
    r'(?P<str>"(?:\\.|[^"\\\r\n])*"|\x27(?:\\.|[^\x27\\\r\n])*\x27)'
    r"|(?P<comment>#[^\r\n]*)"
)

PADRAO_USING_CSHARP = re.compile(
    r"^[ \t]*(?:global[ \t]+)?using[ \t]+(?!var\b)"
    r"(?:"
    r"(?:static[ \t]+)?[A-Za-z_@][A-Za-z0-9_@]*(?:\.[A-Za-z_@][A-Za-z0-9_@]*)*"
    r"|[A-Za-z_@][A-Za-z0-9_@]*[ \t]*=[ \t]*(?:global::)?[A-Za-z_@][A-Za-z0-9_@<>,.\s\[\]]*"
    r")"
    r"[ \t]*;[ \t]*$",
    flags=re.MULTILINE,
)

PADRAO_IMPORTS_PY = re.compile(
    r"^[ \t]*(?:import[ \t]+[^\r\n]+|from[ \t]+\S+[ \t]+import[ \t]+(?:\([\s\S]*?\)|[^\r\n]+))[ \t]*$",
    flags=re.MULTILINE,
)

PADRAO_IMPORTS_TS = re.compile(
    r"^[ \t]*import\s+(?:type\s+)?(?:[\s\S]*?\s+from\s+)?[\x22\x27][^\x22\x27\r\n]+[\x22\x27]\s*;?[ \t]*$",
    flags=re.MULTILINE,
)


def _eh_docstring_python(conteudo: str, inicio: int) -> bool:
    inicio_linha = conteudo.rfind("\n", 0, inicio) + 1
    prefixo = conteudo[inicio_linha:inicio]
    if prefixo.strip():
        return False

    trecho_anterior = conteudo[:inicio_linha].rstrip()
    if not trecho_anterior:
        return True

    ultima_linha = trecho_anterior.splitlines()[-1].rstrip()
    return ultima_linha.endswith(":")


def _processar_familia_c(conteudo: str, remover_comentarios: bool, remover_docstrings: bool) -> str:
    if not remover_comentarios and not remover_docstrings:
        return conteudo

    def substituir(match: re.Match) -> str:
        if match.group("str") is not None:
            return match.group(0)
        if match.group("doc") is not None:
            return "" if remover_docstrings else match.group(0)
        if match.group("comment") is not None:
            if not remover_comentarios:
                return match.group(0)
            texto = match.group(0)
            if texto.startswith("/*"):
                return " " if "\n" not in texto else ""
            return ""
        return match.group(0)

    return PADRAO_FAMILIA_C.sub(substituir, conteudo)


def _processar_python(conteudo: str, remover_comentarios: bool, remover_docstrings: bool) -> str:
    if not remover_comentarios and not remover_docstrings:
        return conteudo

    def substituir(match: re.Match) -> str:
        if match.group("tripla") is not None:
            if remover_docstrings and _eh_docstring_python(conteudo, match.start()):
                return ""
            return match.group(0)
        if match.group("str") is not None:
            return match.group(0)
        if match.group("comment") is not None:
            return "" if remover_comentarios else match.group(0)
        return match.group(0)

    return PADRAO_PYTHON.sub(substituir, conteudo)


def _processar_shell_yaml(conteudo: str, remover_comentarios: bool) -> str:
    if not remover_comentarios:
        return conteudo

    def substituir(match: re.Match) -> str:
        if match.group("str") is not None:
            return match.group(0)
        return ""

    return PADRAO_SHELL_YAML.sub(substituir, conteudo)


def otimizar_conteudo(conteudo: str, ext: str, opcoes: Optional[dict] = None) -> str:
    opcoes = opcoes or {}
    ext = ext.lower()

    remover_comentarios = bool(opcoes.get("remover_comentarios", True))
    remover_docstrings = bool(opcoes.get("remover_docstrings", True))
    remover_usings_csharp = bool(opcoes.get("remover_usings_csharp", True))
    remover_imports = bool(opcoes.get("remover_imports", False))
    remover_regions = bool(opcoes.get("remover_regions", False))
    remover_linhas_vazias = bool(opcoes.get("remover_linhas_vazias", True))
    remover_indentacao = bool(opcoes.get("remover_indentacao", False))
    compactar_xml_html = bool(opcoes.get("compactar_xml_html", True))
    remover_timestamps_logs = bool(opcoes.get("remover_timestamps_logs", True))

    if remover_timestamps_logs and ext in EXT_LOGS:
        conteudo = re.sub(
            r"^\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(\.\d+)?\s*(-|:)?\s*",
            "",
            conteudo,
            flags=re.MULTILINE,
        )

    if ext in EXT_FAMILIA_C:
        conteudo = _processar_familia_c(conteudo, remover_comentarios, remover_docstrings)

        if ext == ".cs":
            if remover_usings_csharp:
                conteudo = PADRAO_USING_CSHARP.sub("", conteudo)
            if remover_regions:
                conteudo = re.sub(r"^[ \t]*#(?:region|endregion)\b[^\r\n]*$", "", conteudo, flags=re.MULTILINE)

        if remover_imports and ext in {".ts", ".js"}:
            conteudo = PADRAO_IMPORTS_TS.sub("", conteudo)

    elif ext in EXT_MARKUP:
        if remover_comentarios:
            conteudo = re.sub(r"<!--[\s\S]*?-->", "", conteudo)
        if compactar_xml_html:
            conteudo = re.sub(r">\s+<", "><", conteudo)

    elif ext == ".py":
        conteudo = _processar_python(conteudo, remover_comentarios, remover_docstrings)
        if remover_imports:
            conteudo = PADRAO_IMPORTS_PY.sub("", conteudo)

    elif ext in {".sh", ".yaml", ".yml"}:
        conteudo = _processar_shell_yaml(conteudo, remover_comentarios)

    if remover_indentacao and ext not in EXT_INDENT_SENSIVEL:
        conteudo = "\n".join(linha.strip() for linha in conteudo.splitlines())

    if remover_linhas_vazias:
        linhas_limpas = []
        linha_anterior_vazia = False
        for linha in conteudo.splitlines():
            linha_strip = linha.rstrip()
            if not linha_strip:
                if not linha_anterior_vazia:
                    linhas_limpas.append("")
                    linha_anterior_vazia = True
            else:
                linhas_limpas.append(linha_strip)
                linha_anterior_vazia = False
        return "\n".join(linhas_limpas).strip()

    return "\n".join(linha.rstrip() for linha in conteudo.splitlines()).strip()
