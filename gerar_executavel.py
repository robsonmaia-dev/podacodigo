import os
import subprocess
import sys
from pathlib import Path

from tools.gerador_icones.gerador import ARQUIVO_ICO, gerar_todos

RAIZ = Path(__file__).resolve().parent


def main():
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("ERRO: PyInstaller não está instalado. Execute: pip install pyinstaller")
        sys.exit(1)

    print("1/2 Regenerando ícone oficial (SVG, PNG, ICO multirresolução e lockups)...")
    gerar_todos(verbose=True)

    print("\n2/2 Compilando executável PodaCodigo.exe com o novo ícone...")
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--name",
        "PodaCodigo",
        "--icon",
        str(ARQUIVO_ICO),
        "--add-data",
        f"{RAIZ / 'icon'}{os.pathsep}icon",
        str(RAIZ / "main.py"),
    ]
    subprocess.run(cmd, cwd=str(RAIZ), check=True)
    print(f"\n✔ Executável gerado em: {RAIZ / 'dist' / 'PodaCodigo.exe'}")


if __name__ == "__main__":
    main()
