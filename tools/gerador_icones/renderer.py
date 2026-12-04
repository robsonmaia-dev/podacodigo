import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

def encontrar_navegador_chromium() -> str:
    # Candidatos no PATH (Linux e Windows)
    candidatos = [
        "msedge",
        "chromium",
        "chromium-browser",
        "google-chrome",
        "google-chrome-stable",
        "brave-browser",
    ]
    for nome in candidatos:
        caminho = shutil.which(nome)
        if caminho:
            return caminho

    # Caminhos padrão no Windows caso não esteja no PATH
    caminhos_windows = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for caminho_win in caminhos_windows:
        if os.path.exists(caminho_win):
            return caminho_win

    raise RuntimeError("Nenhum navegador Chromium (Edge, Chromium ou Chrome) foi localizado.")

def renderizar_svg_para_png(
    svg_content: str,
    output_png: Path,
    size: int = 256,
    width: Optional[int] = None,
    height: Optional[int] = None,
):
    w = width or size
    h = height or size
    edge_exe = encontrar_navegador_chromium()
    temp_dir = Path(tempfile.mkdtemp())
    temp_html = temp_dir / "render.html"

    html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{
    width: {w}px;
    height: {h}px;
    background: transparent !important;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  svg {{
    width: {w}px;
    height: {h}px;
  }}
</style>
</head>
<body>
{svg_content}
</body>
</html>"""

    temp_html.write_text(html_content, encoding="utf-8")

    cmd = [
        edge_exe,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        f"--user-data-dir={temp_dir / 'profile'}",
        "--force-device-scale-factor=1",
        "--default-background-color=00000000",
        "--hide-scrollbars",
        f"--window-size={w},{h}",
        f"--screenshot={str(output_png.resolve())}",
        temp_html.resolve().as_uri(),
    ]

    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15, check=True)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
