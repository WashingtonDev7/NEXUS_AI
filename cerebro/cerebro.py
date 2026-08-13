import subprocess

from .identidade import PERSONALIDADE
from memoria.memoria import buscar_memoria
from memoria.seletor_semantico import selecionar_conhecimento


def pensar(mensagem):

    memoria = buscar_memoria(mensagem)

    conhecimento = selecionar_conhecimento(
        mensagem,
        limite=3
    )

    print("\n=== MEMÓRIA SEMÂNTICA RECUPERADA ===")

    if conhecimento:

        for item in conhecimento:

            entidade, relacao, valor, contexto, origem = item

            print(f"ENTIDADE: {entidade}")
            print(f"RELAÇÃO: {relacao}")
            print(f"VALOR: {valor}")
            print(f"CONTEXTO: {contexto}")
            print(f"ORIGEM: {origem}")
            print()

    else:

        print("Nenhum conhecimento semântico encontrado.")

    print("=== FIM DA MEMÓRIA ===\n")

    prompt = f"""
{PERSONALIDADE}

Você é a NEXUS_AI.

Memória convencional:
{memoria}

Conhecimento semântico relevante:
{conhecimento}

Usuário:
{mensagem}

Use o conhecimento semântico recuperado quando ele for relevante.
Não invente informações que não estejam disponíveis.
Responda de forma clara e objetiva.

NEXUS_AI:
"""

    comando = [
        "ollama",
        "run",
        "llama3.2:3b",
        prompt
    ]

    resultado = subprocess.run(
        comando,
        capture_output=True,
        text=True
    )

    if resultado.returncode != 0:
        return f"Erro no Ollama: {resultado.stderr}"

    return resultado.stdout.strip()


print("Cérebro da NEXUS_AI conectado à memória!")
