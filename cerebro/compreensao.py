"""
Módulo de Compreensão da NEXUS.
Classifica a intenção do usuário e define o objetivo principal.
"""

from typing import Tuple


INTENCOES = {
    "memoria_guardar": [
        "guarde", "guarda", "salvar", "salva", "lembre", "lembrar",
        "anote", "anotar", "meu nome é", "me chamo", "eu sou"
    ],
    "memoria_buscar": [
        "o que você lembra", "qual meu nome", "você lembra", "lembra de",
        "o que eu te falei", "minha informação"
    ],
    "pesquisa": [
        "pesquisar", "pesquise", "pesquisa", "buscar", "busque",
        "o que é", "quem é", "como funciona", "qual é", "versão",
        "hoje", "atualmente", "notícia", "notícias", "últimas"
    ],
    "codigo": [
        "código", "programar", "python", "javascript", "erro",
        "bug", "função", "script", "implementar", "escreva um código"
    ],
    "resumo": [
        "resuma", "resumir", "resumo", "faça um resumo"
    ],
    "analise": [
        "analise", "analisar", "compare", "comparar", "explique",
        "explica", "diferença entre"
    ],
    "conversa": [
        "olá", "oi", "tudo bem", "como você está", "quem é você",
        "o que você faz", "ajuda", "obrigado", "valeu"
    ],
}


def classificar_intencao(texto: str) -> str:
    texto_lower = texto.lower().strip()

    for intencao, palavras in INTENCOES.items():
        if any(p in texto_lower for p in palavras):
            return intencao

    if "?" in texto:
        return "pesquisa"
    return "conversa"


def definir_objetivo(texto: str, intencao: str) -> str:
    mapa = {
        "memoria_guardar": "Armazenar informação na memória de longo prazo",
        "memoria_buscar": "Recuperar informação da memória",
        "pesquisa": "Buscar informações atualizadas na internet e responder",
        "codigo": "Ajudar com programação e código",
        "resumo": "Gerar um resumo claro do conteúdo",
        "analise": "Analisar e explicar o assunto com profundidade",
        "conversa": "Manter uma conversa útil e natural",
    }
    return mapa.get(intencao, "Entender e responder à solicitação do usuário")


def compreender(texto: str) -> Tuple[str, str]:
    """Retorna (intencao, objetivo)"""
    intencao = classificar_intencao(texto)
    objetivo = definir_objetivo(texto, intencao)
    return intencao, objetivo
