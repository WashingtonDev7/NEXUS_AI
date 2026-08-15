#!/usr/bin/env python3
"""
NEXUS_AI v2.0
Assistente inteligente modular criado por Washington Toscano.
"""

from cerebro.ciclo import CicloNexus
from cerebro.identidade import NOME, VERSAO, CRIADOR
from memoria.memoria import guardar_informacao


def main():
    nexus = CicloNexus()

    print("=" * 50)
    print(f"  {NOME} v{VERSAO}")
    print(f"  Criado por {CRIADOR}")
    print("=" * 50)
    print("Digite sua mensagem. Comandos especiais:")
    print("  sair     → encerra")
    print("  status   → mostra status do sistema")
    print()

    while True:
        try:
            mensagem = input("Você: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nNEXUS_AI: Até logo!")
            break

        if not mensagem:
            continue

        if mensagem.lower() in ("sair", "exit", "quit"):
            print("NEXUS_AI: Até logo, Washington!")
            break

        if mensagem.lower() == "status":
            from provedores.ollama import ProvedorOllama
            ollama = ProvedorOllama()
            print(f"\n  Ollama disponível: {ollama.disponivel()}")
            print(f"  Modelo padrão   : {ollama.modelo}")
            print()
            continue

        try:
            resposta = nexus.processar(mensagem)
            print(f"\nNEXUS_AI: {resposta}\n")

            # Atalho: guardar nome automaticamente
            if "meu nome é" in mensagem.lower() or "me chamo" in mensagem.lower():
                # Já é tratado pelo executor, mas garantimos
                pass

        except Exception as erro:
            print("\nNEXUS_AI: Ocorreu um erro durante o processamento.")
            print(f"Detalhes: {erro}\n")


if __name__ == "__main__":
    main()
