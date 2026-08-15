"""
Cérebro legado da NEXUS (mantido por compatibilidade).
A versão principal agora usa o CicloNexus.
"""

from cerebro.identidade import PERSONALIDADE
from memoria.memoria import buscar_aproximado
from provedores.ollama import ProvedorOllama


def pensar(mensagem: str) -> str:
    memoria = buscar_aproximado(mensagem)
    provedor = ProvedorOllama()

    prompt = f"""{PERSONALIDADE}

Memória encontrada:
{memoria}

Usuário:
{mensagem}

NEXUS_AI:"""

    return provedor.gerar(prompt)


print("Cérebro da NEXUS_AI carregado (modo legado).")
