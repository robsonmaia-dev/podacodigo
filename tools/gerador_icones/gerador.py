import sys
import tempfile
from pathlib import Path

from tools.gerador_icones.ico_packer import montar_ico
from tools.gerador_icones.renderer import renderizar_svg_para_png
from tools.gerador_icones.svg_template import (
    SVG_ICONE_MARCA,
    SVG_LOCKUP_CLARO,
    SVG_LOCKUP_ESCURO,
)

RAIZ_PROJETO = Path(__file__).resolve().parent.parent.parent
PASTA_ICONE = RAIZ_PROJETO / "icon"

ARQUIVO_SVG = PASTA_ICONE / "icone.svg"
ARQUIVO_PNG = PASTA_ICONE / "icone.png"
ARQUIVO_ICO = PASTA_ICONE / "icone.ico"
ARQUIVO_LOCKUP_ESCURO = PASTA_ICONE / "lockup_escuro.png"
ARQUIVO_LOCKUP_CLARO = PASTA_ICONE / "lockup_claro.png"


def gerar_todos(verbose: bool = True):
    PASTA_ICONE.mkdir(exist_ok=True)

    with open(ARQUIVO_SVG, "w", encoding="utf-8") as f:
        f.write(SVG_ICONE_MARCA)
    if verbose:
        print(f"✔ SVG salvo: {ARQUIVO_SVG}")

    if verbose:
        print("ℹ Renderizando ícone e lockups via Chromium Headless...")

    renderizar_svg_para_png(SVG_ICONE_MARCA, ARQUIVO_PNG, size=256)
    if verbose:
        print(f"✔ PNG 256x256 gerado: {ARQUIVO_PNG}")

    renderizar_svg_para_png(SVG_LOCKUP_ESCURO, ARQUIVO_LOCKUP_ESCURO, width=169, height=40)
    renderizar_svg_para_png(SVG_LOCKUP_CLARO, ARQUIVO_LOCKUP_CLARO, width=169, height=40)
    if verbose:
        print(f"✔ Lockups (escuro e claro) gerados em: {PASTA_ICONE}")

    camadas_ico = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for tam in (16, 32, 48, 64):
            png_tmp = tmp_path / f"icone_{tam}.png"
            renderizar_svg_para_png(SVG_ICONE_MARCA, png_tmp, size=tam)
            camadas_ico.append((tam, png_tmp.read_bytes()))

    camadas_ico.append((256, ARQUIVO_PNG.read_bytes()))

    ico_bytes = montar_ico(camadas_ico)
    with open(ARQUIVO_ICO, "wb") as f:
        f.write(ico_bytes)

    if verbose:
        print(f"✔ ICO multirresolução gerado: {ARQUIVO_ICO}")


def garantir_icones():
    if getattr(sys, "frozen", False):
        return

    if not (
        ARQUIVO_SVG.exists()
        and ARQUIVO_PNG.exists()
        and ARQUIVO_ICO.exists()
        and ARQUIVO_LOCKUP_ESCURO.exists()
        and ARQUIVO_LOCKUP_CLARO.exists()
    ):
        gerar_todos(verbose=True)


if __name__ == "__main__":
    gerar_todos(verbose=True)
