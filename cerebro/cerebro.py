import subprocess
from .identidade import PERSONALIDADE
from memoria.memoria import buscar_memoria


def pensar(mensagem):

    memoria = buscar_memoria(mensagem)

    prompt = f"""
{PERSONALIDADE}

Memória encontrada:
{memoria}

Usuário:
{mensagem}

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

    return resultado.stdout

print("Cérebro da NEXUS_AI conectado à memória!")