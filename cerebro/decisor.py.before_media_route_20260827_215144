"""
Decisor da NEXUS_AI
Decide de onde a resposta deve vir:
- memoria
- conhecimento
- internet
- conversa
- memoria+internet
"""

from dataclasses import dataclass
from typing import Literal


Origem = Literal[
    "memoria",
    "conhecimento",
    "internet",
    "conversa",
    "memoria+internet"
]


@dataclass
class Decisao:
    origem: Origem
    confianca_minima: float = 0.55
    motivo: str = ""
    forcar_pesquisa: bool = False


class DecisorNexus:

    def decidir(self, estado) -> Decisao:
        pergunta = (getattr(estado, "pergunta", "") or "").lower().strip()
        intencao = getattr(estado, "intencao", "conversa") or "conversa"

        # 1. Identidade / dados pessoais → memória
        if self._eh_identidade(pergunta):
            return Decisao(
                origem="memoria",
                confianca_minima=0.45,
                motivo="Pergunta de identidade / dados pessoais"
            )

        # 2. Pedido explícito de memória
        if self._pede_memoria(pergunta):
            return Decisao(
                origem="memoria",
                confianca_minima=0.40,
                motivo="Usuário pediu explicitamente memória"
            )

        # 3. Informação temporal / dinâmica → internet
        if self._eh_temporal(pergunta):
            return Decisao(
                origem="internet",
                motivo="Informação temporal / em tempo real",
                forcar_pesquisa=True
            )

        # 4. Intenção já classificada pelo pensamento
        if intencao == "memoria_guardar":
            return Decisao(
                origem="memoria",
                motivo="Pedido de gravação na memória"
            )

        if intencao == "memoria_buscar":
            return Decisao(
                origem="memoria",
                confianca_minima=0.45,
                motivo="Intenção classificada como busca de memória"
            )

        if intencao == "pesquisa":
            return Decisao(
                origem="internet",
                motivo="Intenção classificada como pesquisa",
                forcar_pesquisa=True
            )

        # 5. Conversa simples / social
        if self._eh_conversa_simples(pergunta) or intencao == "conversa":
            return Decisao(
                origem="conversa",
                motivo="Conversa simples / social"
            )

        # 6. Padrão: tenta memória primeiro
        return Decisao(
            origem="memoria",
            confianca_minima=0.55,
            motivo="Tenta memória primeiro; se confiança baixa → pesquisa"
        )

    # ======================================================
    # HELPERS
    # ======================================================

    def _eh_identidade(self, texto: str) -> bool:
        frases = [
            "meu nome", "qual meu nome", "qual é meu nome",
            "quem sou eu", "quem eu sou", "você sabe meu nome",
            "sabe meu nome", "me chamo", "eu sou"
        ]
        return any(f in texto for f in frases)

    def _pede_memoria(self, texto: str) -> bool:
        frases = [
            "lembra", "você lembra", "voce lembra",
            "o que eu te disse", "o que eu falei",
            "na memória", "na memoria",
            "você tem guardado", "ja te contei", "já te contei",
            "você se lembra", "voce se lembra"
        ]
        return any(f in texto for f in frases)

    def _eh_temporal(self, texto: str) -> bool:
        palavras = [
            "agora", "hoje", "atual", "atualmente",
            "cotação", "cotacao", "preço do", "preco do",
            "notícia", "noticia", "últimas notícias",
            "em tempo real", "neste momento",
            "bitcoin", "dólar", "dolar", "clima", "tempo em",
            "quanto está", "quanto esta"
        ]
        return any(p in texto for p in palavras)

    def _eh_conversa_simples(self, texto: str) -> bool:
        if len(texto.split()) <= 4:
            sociais = [
                "oi", "olá", "ola", "e aí", "eai", "kkkk", "haha",
                "obrigado", "valeu", "beleza", "tudo bem",
                "como você está", "como voce esta",
                "você está aprendendo", "voce esta aprendendo"
            ]
            return any(s in texto for s in sociais)
        return False
