<picture>
  <source media="(prefers-color-scheme: dark)" srcset="icon/logo-robsonmaia-dev.svg">
  <source media="(prefers-color-scheme: light)" srcset="icon/logo-robsonmaia-dev-claro.svg">
  <img alt="robsonmaia-dev" src="icon/logo-robsonmaia-dev.svg">
</picture>

# Poda Código

[![Python](https://img.shields.io/badge/Python-3.10%2B-FF6B00?style=for-the-badge&logo=python&logoColor=FFFFFF)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/Tkinter-Desktop%20UI-1E1E24?style=for-the-badge&logo=python&logoColor=FF6B00)](https://docs.python.org/3/library/tkinter.html)
[![PyInstaller](https://img.shields.io/badge/Build-Execut%C3%A1vel%20Windows-1E1E24?style=for-the-badge)](#compila%C3%A7%C3%A3o-de-execut%C3%A1vel)
[![Identidade](https://img.shields.io/badge/UI-robsonmaia--dev-FF6B00?style=for-the-badge)](#identidade-visual)

> Ferramenta desktop para **filtrar repositórios, podar ruído sintático e consolidar código limpo** em contexto pronto para **LLMs** — com estimativa de tokens em tempo real, alternância instantânea entre modos **Escuro** e **Claro** e empacotamento autônomo para **Windows**.

---

## Sumário

- [Recursos Principais](#recursos-principais)
- [Perfis e Podagem de Código](#perfis-e-podagem-de-código)
- [Arquitetura do Projeto](#arquitetura-do-projeto)
- [Identidade Visual](#identidade-visual)
- [Como Executar Localmente](#como-executar-localmente)
- [Compilação de Executável](#compilação-de-executável)
- [Autor](#autor)

---

## Recursos Principais

- [x] **Seleção Inteligente em Árvore:** Visualização hierárquica do repositório com marcação tri-estado (`☑`, `☐`, `◐`), atalho por tecla `Espaço`, filtro textual em tempo real e filtro lateral por extensão.
- [x] **Podagem Segura de Tokens:** Remove comentários (`//`, `/* */`, `#`, `<!-- -->`), documentação XML e docstrings, diretivas `using` de namespace em C# (preservando `using (...)` e `using var`), `import`s em Python/TypeScript, `#region`/`#endregion`, linhas vazias duplicadas, compactação XML/HTML/XAML e timestamps de logs — preservando literais de string.
- [x] **Estimativa Instantânea de Contexto:** Calcula em tempo real a quantidade aproximada de tokens dos arquivos selecionados e o percentual exato de economia obtido após a limpeza.
- [x] **Árvore ASCII no Topo:** Gera automaticamente a estrutura visual dos arquivos selecionados no início do contexto consolidado para orientar a IA sobre a arquitetura do projeto.
- [x] **Saída Flexível:** Envia o contexto consolidado direto para a Área de Transferência (`Ctrl+V` no chat da IA), mescla em arquivo `.txt` único ou exporta os arquivos otimizados individualmente.
- [x] **Alternância Claro / Escuro em Tempo Real:** Troque entre o modo *dark-first* (`#1E1E24`) e o modo claro (`#FFFFFF`) direto pelo cabeçalho ou nas configurações, com persistência automática.
- [x] **Gerador Nativo de Ícones:** Renderiza o monograma `[R}]` em `.svg`, `.png` e `.ico` multirresolução (`16` a `256px`) via Chromium/Edge Headless, sem dependências pesadas.

---

## Perfis e Podagem de Código

O scanner descarta automaticamente diretórios de build/cache (`.git`, `bin`, `obj`, `node_modules`, `.venv`, `dist`, `__pycache__`, etc.) e arquivos binários, aplicando regras dedicadas por stack:

| Perfil | Arquivos Essenciais | Ruídos Ignorados Automaticamente |
| --- | --- | --- |
| **C#** | `.cs`, `.xaml`, `.rdlc`, `.csproj`, `.config`, `appsettings*.json` | `*.g.cs`, `*.g.i.cs`, `AssemblyInfo.cs`, `project.assets.json`, `*.Designer.cs` *(opcional)* |
| **Angular** | `.ts`, `.html`, `.scss`, `.css`, `angular.json`, `tsconfig.json`, `package.json` | `*.spec.ts`, `*.test.ts`, `polyfills.ts`, `test.ts`, lockfiles |
| **Python** | `.py`, `requirements.txt`, `pyproject.toml`, `Dockerfile`, `.env.example` | `.pyc`, `*_pb2.py`, `poetry.lock`, `Pipfile.lock`, `requirements-dev.txt` |
| **Geral** | Todos os arquivos de texto/scripts do repositório | Lockfiles e pastas/binários ignorados |

---

## Arquitetura do Projeto

```mermaid
flowchart LR
    MAIN["Entrada (main.py)"] --> UI["Interface Tkinter (ui/app.py e modal_config.py)"]
    MAIN --> ICONS["Gerador de Icones (tools/gerador_icones)"]
    UI --> TEMA["Tema Escuro/Claro (ui/tema.py)"]
    UI --> CORE["Motor de Podagem (core/filters, optimizer, processor)"]
    UI --> CFG["Persistencia Local (config.py)"]
```

### Estrutura de Diretórios

```text
├── core/
│   ├── filters.py          # Filtros de pastas, binarios e perfis por stack
│   ├── optimizer.py        # Motor regex de podagem segura preservando strings
│   └── processor.py        # Scanner, arvore ASCII, mesclagem e exportacao
├── tools/
│   └── gerador_icones/
│       ├── gerador.py      # Orquestrador de SVG, PNG, ICO e lockups
│       ├── ico_packer.py   # Empacotador binario ICO multirresolucao
│       ├── renderer.py     # Renderizacao headless via Edge/Chromium
│       └── svg_template.py # Templates vetoriais oficiais da marca
├── ui/
│   ├── app.py              # Janela principal, arvore tri-estado e acoes
│   ├── modal_config.py     # Modal de regras de podagem, filtros e tema
│   └── tema.py             # Paleta 3 cores (Escuro/Claro) e estilos ttk
├── icon/                   # Icones SVG, PNG, ICO e lockups da marca
├── config.py               # Configuracoes padrao e migracao de chaves legadas
├── gerar_executavel.py     # Empacotamento automatizado via PyInstaller
└── main.py                 # Ponto de entrada da aplicacao
```

---

## Identidade Visual

Este projeto segue integralmente o **Manual de Identidade Visual — robsonmaia-dev**, operando sob a regra estrita de 3 cores e modulação tonal sem cores terciárias concorrentes:

| Token | Cor | Hexadecimal | Aplicação |
| --- | --- | --- | --- |
| **Destaque / Ação** | Laranja Primário | `#FF6B00` | CTA principal, bordas de ação secundária, seleção na árvore e `[R}]` |
| **Superfície / Base** | Grafite Escuro | `#1E1E24` | Fundo global *dark-first*, contêiner do ícone e tipografia no modo claro |
| **Contraste / Leitura** | Branco Puro | `#FFFFFF` | Tipografia (`100%` / `90%` / `65%`), bordas sutis e base do modo claro |

---

## Como Executar Localmente

O **Poda Código** utiliza apenas a biblioteca padrão do Python (incluindo `tkinter`/`ttk`) — não há dependências externas obrigatórias para rodar o aplicativo.

```bash
# 1. Clonar o repositorio
git clone https://github.com/robsonmaia-dev/podacodigo.git
cd podacodigo

# 2. Executar a aplicacao (Python 3.10+)
python main.py
```

*(Opcional: caso deseje regenerar os arquivos em `icon/` no Windows com Microsoft Edge instalado, execute `python -m tools.gerador_icones.gerador`.)*

---

## Compilação de Executável

Para gerar o executável standalone para Windows com o ícone oficial `[R}]` embutido:

```bash
pip install pyinstaller
python gerar_executavel.py
```

O artefato final será gerado em `dist/PodaCodigo.exe`.

---

## Autor

Desenvolvido por **robsonmaia-dev**.
