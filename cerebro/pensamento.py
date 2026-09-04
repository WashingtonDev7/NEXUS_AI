"""
Módulo de Pensamento inicial da NEXUS.
Cria o EstadoPensamento a partir da percepção e compreensão.
"""

from cerebro.estado import EstadoPensamento
from cerebro.percepcao import perceber
from cerebro.compreensao import compreender


class PensamentoNexus:

    def __init__(self, pergunta: str):
        self.pergunta = pergunta

    def analisar(self) -> EstadoPensamento:

        percepcao = perceber(self.pergunta)

        intencao, objetivo = compreender(
            percepcao["texto_limpo"]
        )

        estado = EstadoPensamento(
            pergunta=percepcao["texto_limpo"]
        )

        estado.objetivo = objetivo
        estado.intencao = intencao

        estado.metadados["percepcao"] = percepcao

        # Confiança inicial neutra.
        # Não representa qualidade da resposta.
        estado.confianca = 0.0

        estado.adicionar_info(
            f"Intenção detectada: {intencao}",
            origem="pensamento"
        )

        estado.adicionar_info(
            f"Objetivo: {objetivo}",
            origem="pensamento"
        )

        return estado