"""
Interface de memória da NEXUS_AI.
"""

from memoria.banco import salvar, lembrar_exato, buscar_por_palavras, listar_tudo


def guardar_informacao(chave: str, valor: str):
    salvar(chave, valor)
    print(f"NEXUS_AI: Informação guardada → '{chave}'")


def buscar_memoria(pergunta: str) -> str:
    """Busca exata (compatibilidade com versão antiga)."""
    resultado = lembrar_exato(pergunta)

    if resultado:
        return resultado

    return "Não encontrei essa informação."


def buscar_aproximado(pergunta: str) -> str:
    """
    Busca mais inteligente:
    1. Tenta match exato
    2. Tenta por palavras-chave
    """

    # 1. Busca exata
    exato = lembrar_exato(pergunta)

    if exato:
        return exato

    # 2. Busca por palavras
    resultados = buscar_por_palavras(pergunta, limit=3)

    if resultados:
        # Retorna a memória mais relevante
        chave, valor = resultados[0]
        return valor

    return "Não encontrei essa informação."


def contexto_relevante(pergunta: str, limit: int = 3) -> str:
    """
    Busca várias memórias relevantes para enviar
    como contexto aos modelos da NEXUS.
    """

    resultados = buscar_por_palavras(pergunta, limit=limit)

    if not resultados:
        return "Nenhuma memória relevante encontrada."

    memorias = []

    for chave, valor in resultados:
        memorias.append(
            f"[{chave}] {valor}"
        )

    return "\n".join(memorias)


def listar_memorias(limit: int = 20):
    return listar_tudo(limit)


print("Sistema de memória carregado!")