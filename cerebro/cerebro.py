"""
Cérebro legado da NEXUS (mantido por compatibilidade).
A versão principal agora usa o CicloNexus.
"""

from cerebro.identidade import PERSONALIDADE, NOME, VERSAO, CRIADOR
from memoria.memoria import contexto_relevante
from provedores.ollama import ProvedorOllama


def pensar(mensagem: str) -> str:
    """
    Processa a mensagem usando:
    - identidade da NEXUS
    - memórias relevantes
    - modelo local
    """

    memoria = contexto_relevante(mensagem, limit=5)

    provedor = ProvedorOllama()

    prompt = f"""{PERSONALIDADE}

=== IDENTIDADE OFICIAL ===
Nome: {NOME}
Versão: {VERSAO}
Criador: {CRIADOR}

REGRA DE IDENTIDADE:
Washington Toscano é uma pessoa.
Washington Toscano é o criador e desenvolvedor da NEXUS_AI.
Washington Toscano NÃO é uma empresa.
Se perguntarem quem criou você, responda:
"Washington Toscano é meu criador."

=== MEMÓRIAS RELEVANTES ===
{memoria}

=== USUÁRIO ===
{mensagem}

=== NEXUS_AI ===
"""

    return provedor.gerar(prompt)


print("Cérebro da NEXUS_AI carregado (modo legado).")