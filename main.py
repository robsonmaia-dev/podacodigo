"""
Ponto de entrada do Unificador Inteligente de Código para IA.
Gera os ícones automaticamente se não existirem.
"""
from tools.gerador_icones import garantir_icones
from ui.app import AppUnificador

if __name__ == "__main__":
    # Garante os ícones antes de iniciar a janela
    garantir_icones()
    
    app = AppUnificador()
    app.mainloop()