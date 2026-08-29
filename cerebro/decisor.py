"""
Decisor da NEXUS_AI

Política:
1. Mídia -> módulo de mídia
2. Identidade/memória explícita -> memória
3. Perguntas sobre a própria NEXUS -> conhecimento interno
4. Pesquisa explicitamente solicitada -> internet
5. Informação realmente temporal -> internet
6. Conversa simples -> conversa
7. Padrão -> conhecimento interno / memória
"""

from dataclasses import dataclass
from typing import Literal


Origem = Literal[
    "memoria",
    "conhecimento",
    "internet",
    "conversa",
    "memoria+internet",
    "imagem",
    "video",
]


@dataclass
class Decisao:
    origem: Origem
    confianca_minima: float = 0.55
    motivo: str = ""
    forcar_pesquisa: bool = False


class DecisorNexus:

    def decidir(self, estado) -> Decisao:

        pergunta = (
            getattr(estado, "pergunta", "") or ""
        ).lower().strip()

        intencao = (
            getattr(estado, "intencao", "conversa")
            or "conversa"
        )

        # ======================================================
        # 1. MÍDIA
        # ======================================================

        if intencao == "imagem":
            return Decisao(
                origem="imagem",
                confianca_minima=0.40,
                motivo="Intenção classificada como geração de imagem",
            )

        if intencao == "video":
            return Decisao(
                origem="video",
                confianca_minima=0.40,
                motivo="Intenção classificada como geração de vídeo",
            )

        # ======================================================
        # 2. IDENTIDADE / MEMÓRIA EXPLÍCITA
        # ======================================================

        if self._eh_identidade(pergunta):
            return Decisao(
                origem="memoria",
                confianca_minima=0.45,
                motivo="Pergunta de identidade / dados pessoais",
            )

        if self._pede_memoria(pergunta):
            return Decisao(
                origem="memoria",
                confianca_minima=0.40,
                motivo="Usuário pediu explicitamente memória",
            )

        # ======================================================
        # 3. PRIMEIRO: VERIFICAR SE É SOBRE A PRÓPRIA NEXUS
        #
        # "O que você sabe sobre nosso sistema hoje?"
        #
        # NÃO deve virar internet apenas por causa de "hoje".
        # ======================================================

        if self._eh_sobre_nexus(pergunta):
            return Decisao(
                origem="conhecimento",
                confianca_minima=0.35,
                motivo="Pergunta sobre a própria NEXUS; prioriza conhecimento interno",
            )

        # ======================================================
        # 4. PEDIDO EXPLÍCITO DE PESQUISA
        # ======================================================

        if self._pede_pesquisa(pergunta):
            return Decisao(
                origem="internet",
                motivo="Usuário solicitou pesquisa na internet",
                forcar_pesquisa=True,
            )

        # ======================================================
        # 5. INTENÇÃO DE MEMÓRIA
        # ======================================================

        if intencao == "memoria_guardar":
            return Decisao(
                origem="memoria",
                motivo="Pedido de gravação na memória",
            )

        if intencao == "memoria_buscar":
            return Decisao(
                origem="memoria",
                confianca_minima=0.45,
                motivo="Intenção classificada como busca de memória",
            )

        # ======================================================
        # 6. PESQUISA CLASSIFICADA PELO CÉREBRO
        # ======================================================

        if intencao == "pesquisa":
            return Decisao(
                origem="internet",
                motivo="Intenção classificada como pesquisa",
                forcar_pesquisa=True,
            )

        # ======================================================
        # 7. INFORMAÇÃO REALMENTE TEMPORAL
        #
        # Só depois de excluir perguntas internas.
        # ======================================================

        if self._eh_temporal_real(pergunta):
            return Decisao(
                origem="internet",
                motivo="Informação externa temporal / dinâmica",
                forcar_pesquisa=True,
            )

        # ======================================================
        # 8. CONVERSA SIMPLES
        # ======================================================

        if self._eh_conversa_simples(pergunta):
            return Decisao(
                origem="conversa",
                motivo="Conversa simples / social",
            )

        # ======================================================
        # 9. PADRÃO
        #
        # Perguntas de conhecimento devem tentar o conhecimento
        # interno antes da internet.
        # ======================================================

        return Decisao(
            origem="conhecimento",
            confianca_minima=0.50,
            motivo="Pergunta de conhecimento; prioriza fontes internas",
        )

    # ==========================================================
    # HELPERS
    # ==========================================================

    def _eh_identidade(self, texto: str) -> bool:

        frases = [
            "meu nome",
            "qual meu nome",
            "qual é meu nome",
            "qual e meu nome",
            "quem sou eu",
            "quem eu sou",
            "você sabe meu nome",
            "voce sabe meu nome",
            "sabe meu nome",
            "me chamo",
        ]

        return any(f in texto for f in frases)

    # ----------------------------------------------------------

    def _pede_memoria(self, texto: str) -> bool:

        frases = [
            "lembra",
            "você lembra",
            "voce lembra",
            "o que eu te disse",
            "o que eu falei",
            "na memória",
            "na memoria",
            "você tem guardado",
            "voce tem guardado",
            "já te contei",
            "ja te contei",
            "você se lembra",
            "voce se lembra",
        ]

        return any(f in texto for f in frases)

    # ----------------------------------------------------------

    def _eh_sobre_nexus(self, texto: str) -> bool:

        entidades = [
            "nexus",
            "nexus_ai",
            "nexus ai",
            "nosso sistema",
            "nosso projeto",
            "nosso código",
            "nosso codigo",
            "nosso software",
            "arquitetura da nexus",
            "sistema da nexus",
            "projeto da nexus",
        ]

        contexto_interno = [
            "o que você sabe",
            "o que voce sabe",
            "o que sabe",
            "como funciona",
            "como está funcionando",
            "como esta funcionando",
            "como funciona nosso",
            "como está nosso",
            "como esta nosso",
            "sobre nosso",
            "sobre a nexus",
            "sobre o nexus",
        ]

        tem_entidade = any(
            termo in texto
            for termo in entidades
        )

        tem_contexto = any(
            termo in texto
            for termo in contexto_interno
        )

        return tem_entidade and (
            tem_contexto
            or len(texto.split()) >= 4
        )

    # ----------------------------------------------------------

    def _pede_pesquisa(self, texto: str) -> bool:

        frases = [
            "pesquise na internet",
            "pesquisa na internet",
            "pesquisar na internet",
            "procure na internet",
            "procura na internet",
            "busque na internet",
            "busca na internet",
            "consulte a internet",
            "pesquise na web",
            "pesquisa na web",
            "procure na web",
            "busque na web",
            "pesquise online",
            "procure online",
        ]

        return any(f in texto for f in frases)

    # ----------------------------------------------------------

    def _eh_temporal_real(self, texto: str) -> bool:

        # Termos que normalmente indicam informação externa
        # que pode mudar com o tempo.

        indicadores = [
            "preço do",
            "preco do",
            "cotação",
            "cotacao",
            "valor do dólar",
            "valor do dolar",
            "valor do bitcoin",
            "bitcoin agora",
            "bitcoin hoje",
            "dólar agora",
            "dolar agora",
            "dólar hoje",
            "dolar hoje",
            "notícias",
            "noticias",
            "últimas notícias",
            "ultimas noticias",
            "clima",
            "tempo em",
            "previsão do tempo",
            "previsao do tempo",
            "resultado do jogo",
            "jogo de hoje",
            "placar",
            "em tempo real",
            "neste momento",
            "agora quanto",
            "quanto está",
            "quanto esta",
        ]

        return any(
            termo in texto
            for termo in indicadores
        )

    # ----------------------------------------------------------

    def _eh_conversa_simples(self, texto: str) -> bool:

        if len(texto.split()) > 4:
            return False

        sociais = [
            "oi",
            "olá",
            "ola",
            "e aí",
            "e ai",
            "eai",
            "kkkk",
            "haha",
            "obrigado",
            "valeu",
            "beleza",
            "tudo bem",
            "como você está",
            "como voce esta",
        ]

        return any(
            s in texto
            for s in sociais
        )
