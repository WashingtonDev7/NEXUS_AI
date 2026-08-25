
#!/usr/bin/env python3
"""
NEXUS_AI v2.0
Assistente inteligente modular criado por Washington Toscano.
"""

from cerebro.ciclo import CicloNexus
from cerebro.identidade import NOME, VERSAO, CRIADOR
from memoria.memoria import guardar_informacao
from provedores.gerenciador_deephat import (
    iniciar_deephat,
    parar_deephat,
)


def main():
    # ==========================================================
    # Inicialização automática do DeepHat
    # ==========================================================

    print("NEXUS_AI: verificando servidor DeepHat...")

    if iniciar_deephat():
        print("NEXUS_AI: DeepHat pronto.")
    else:
        print("NEXUS_AI: Não foi possível iniciar o DeepHat.")
        print("NEXUS_AI: Continuando com os outros componentes disponíveis.")

    try:
        # ======================================================
        # Inicialização do cérebro da NEXUS
        # ======================================================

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

            # ==================================================
            # Comando sair
            # ==================================================

            if mensagem.lower() in ("sair", "exit", "quit"):
                print("NEXUS_AI: Até logo, Washington!")
                break

            # ==================================================
            # Comando status
            # ==================================================

            if mensagem.lower() == "status":
                try:
                    from provedores.deephat import ProvedorDeepHat

                    deephat = ProvedorDeepHat()

                    print("\n" + "=" * 50)
                    print("  STATUS DA NEXUS_AI")
                    print("=" * 50)

                    print(
                        f"  DeepHat disponível : "
                        f"{deephat.disponivel()}"
                    )

                    print(
                        "  Servidor           : "
                        "http://127.0.0.1:8080"
                    )

                except Exception as erro:
                    print(f"  DeepHat: erro ao verificar ({erro})")

                # Ollama permanece apenas como informação de
                # compatibilidade enquanto outros módulos antigos
                # ainda puderem utilizá-lo.
                try:
                    from provedores.ollama import ProvedorOllama

                    ollama = ProvedorOllama()

                    print(
                        f"  Ollama disponível  : "
                        f"{ollama.disponivel()}"
                    )

                    print(
                        f"  Modelo Ollama      : "
                        f"{ollama.modelo}"
                    )

                except Exception:
                    print("  Ollama              : não configurado")

                print("=" * 50)
                print()

                continue

            # ==================================================
            # Processamento da mensagem
            # ==================================================

            try:
                resposta = nexus.processar(mensagem)

                print(f"\nNEXUS_AI: {resposta}\n")

                # ==================================================
                # Atalho: guardar nome automaticamente
                # ==================================================

                if (
                    "meu nome é" in mensagem.lower()
                    or "me chamo" in mensagem.lower()
                ):
                    # Já tratado pelo executor,
                    # mas mantemos este ponto para futuras expansões.
                    pass

            except Exception as erro:
                print(
                    "\nNEXUS_AI: Ocorreu um erro durante "
                    "o processamento."
                )

                print(f"Detalhes: {erro}\n")

    finally:
        # ==========================================================
        # Encerramento automático do DeepHat
        # ==========================================================

        print("\nNEXUS_AI: encerrando servidor DeepHat...")
        parar_deephat()


if __name__ == "__main__":
    main()
