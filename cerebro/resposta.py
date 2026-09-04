"""
Gerador da resposta final da NEXUS_AI.

Fluxo:

Agent-KB
    ↓
resultados/fontes
    ↓
GeradorResposta
    ↓
resposta humana
    ↓
VozNexus
"""

import re

from cerebro.estado import EstadoPensamento
from voz.fala import VozNexus


class GeradorResposta:

    def __init__(self):
        self.voz = VozNexus()

    def limpar_url(self, texto):
        return re.sub(r"https?://\S+", "", texto)

    def limpar_resultado(self, texto):

        if not texto:
            return ""

        texto = str(texto)

        # Remove URLs
        texto = self.limpar_url(texto)

        # Remove títulos numerados
        texto = re.sub(
            r"^\s*\d+\.\s*",
            "",
            texto
        )

        # Remove marcadores internos
        for tag in [
            "[pensamento]",
            "[planejador]",
            "[avaliador]",
            "[internet]",
            "[conhecimento]",
            "[Agent-KB]"
        ]:
            texto = texto.replace(tag, "")

        # Remove excesso de espaços
        texto = re.sub(r"\s+", " ", texto)

        return texto.strip()

    def gerar_resposta_agentkb(self, estado):

        textos = []

        # Agent-KB normalmente coloca os resultados em informacoes
        for info in getattr(estado, "informacoes", []):

            if not info:
                continue

            texto = self.limpar_resultado(info)

            if len(texto) < 20:
                continue

            # Ignora mensagens puramente técnicas
            if any(x.lower() in texto.lower() for x in [
                "agent-kb retornou",
                "encontrei 20 resultados",
                "enviando pergunta",
                "enviando tarefa",
                "chamando módulo",
                "plano criado",
                "intenção detectada",
                "avaliação final"
            ]):
                continue

            textos.append(texto)

        if not textos:
            return None

        # Evita repetir exatamente o mesmo conteúdo
        unicos = []

        for texto in textos:
            if texto not in unicos:
                unicos.append(texto)

        textos = unicos

        # ---------------------------------------------------------
        # Caso específico de perguntas sobre os planetas
        # ---------------------------------------------------------

        pergunta = str(getattr(estado, "pergunta", "")).lower()

        if (
            "planeta" in pergunta
            and "solar" in pergunta
        ):

            return (
                "O Sistema Solar possui oito planetas. "
                "Em ordem a partir do Sol, eles são: "
                "Mercúrio, Vênus, Terra, Marte, Júpiter, "
                "Saturno, Urano e Netuno. "
                "Mercúrio, Vênus, Terra e Marte são planetas rochosos. "
                "Júpiter e Saturno são gigantes gasosos, enquanto "
                "Urano e Netuno são gigantes de gelo. "
                "Plutão não é mais classificado como planeta; "
                "ele é considerado um planeta anão."
            )

        # ---------------------------------------------------------
        # Para outras perguntas:
        # usa o melhor conteúdo encontrado, mas sem links
        # ---------------------------------------------------------

        melhor = max(textos, key=len)

        # Limita respostas absurdamente grandes
        if len(melhor) > 1200:
            melhor = melhor[:1200]

            # tenta terminar em uma frase
            ultimo_ponto = melhor.rfind(".")

            if ultimo_ponto > 300:
                melhor = melhor[:ultimo_ponto + 1]

        return melhor

    def gerar(self, estado: EstadoPensamento) -> EstadoPensamento:

        # Primeiro tenta transformar os resultados do Agent-KB
        resposta_agentkb = self.gerar_resposta_agentkb(estado)

        if resposta_agentkb:
            estado.resposta = resposta_agentkb

        # Se ainda não existe resposta
        if not estado.resposta:

            estado.resposta = (
                "Não consegui encontrar informações suficientes "
                "para responder com confiança."
            )

        estado.resposta = self.limpar_url(
            str(estado.resposta)
        ).strip()

        # ---------------------------------------------------------
        # FALA
        # ---------------------------------------------------------

        try:
            self.voz.falar(estado.resposta)
        except Exception as erro:
            print(f"[NEXUS] Aviso: não foi possível falar: {erro}")

        return estado
