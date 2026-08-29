"""
EvoMAS v0.2 da NEXUS_AI.

Corrige duas questões da primeira execução:
1. não trata falha de geração como experiência de alta qualidade;
2. normaliza prefixos como "Você:" antes de salvar a tarefa.
"""

from __future__ import annotations

import re
from typing import Optional

from .avaliador import AvaliadorEvolutivo
from .experiencia import Experiencia
from .memoria_evolutiva import MemoriaEvolutiva


class EvoMAS:
    """Núcleo evolutivo da NEXUS_AI."""

    def __init__(
        self,
        caminho_memoria: str = "evolucao/memoria.json",
    ):
        self.memoria = MemoriaEvolutiva(caminho_memoria)

    @staticmethod
    def normalizar_tarefa(tarefa: str) -> str:
        """
        Remove prefixos de interface e normaliza espaços.
        """
        texto = (tarefa or "").strip()

        texto = re.sub(
            r"^\s*(?:Você|Voce|NEXUS_AI)\s*:\s*",
            "",
            texto,
            flags=re.IGNORECASE,
        )

        return " ".join(texto.split())

    @staticmethod
    def _score_estado(estado) -> float:
        """
        Score evolutivo da execução.

        Importante:
        confiança não é usada sozinha.

        Uma resposta vazia ou mensagem de falha recebe score 0.
        """
        resposta = str(getattr(estado, "resposta", "") or "").strip()

        falhas = (
            "no momento não consegui gerar uma resposta",
            "no momento nao consegui gerar uma resposta",
            "não consegui processar",
            "nao consegui processar",
            "não foi possível",
            "nao foi possivel",
        )

        resposta_falhou = any(
            marcador in resposta.lower()
            for marcador in falhas
        )

        if not resposta or resposta_falhou:
            return 0.0

        valor = float(
            getattr(estado, "confianca", 0.0)
        )

        return max(
            0.0,
            min(1.0, valor / 100.0),
        )

    @staticmethod
    def _acao_estado(estado) -> str:
        decisao = getattr(estado, "decisao", None)

        origem = getattr(decisao, "origem", None)
        motivo = getattr(decisao, "motivo", None)

        plano = getattr(estado, "plano", None) or []

        partes = []

        if origem:
            partes.append(f"origem={origem}")

        if motivo:
            partes.append(f"motivo={motivo}")

        if plano:
            partes.append(
                "plano=" + " | ".join(
                    str(item) for item in plano
                )
            )

        return "; ".join(partes) or "execução padrão"

    def _melhor_experiencia(
        self,
        tarefa: str,
    ) -> Optional[Experiencia]:
        alvo = self.normalizar_tarefa(tarefa)

        candidatas = [
            experiencia
            for experiencia in self.memoria.todas()
            if self.normalizar_tarefa(
                experiencia.tarefa
            ) == alvo
        ]

        if not candidatas:
            return None

        return max(
            candidatas,
            key=lambda experiencia:
                experiencia.resultado_novo,
        )

    def orientar(self, estado):
        """
        Recupera a melhor experiência anterior
        para a mesma tarefa.
        """
        tarefa = self.normalizar_tarefa(
            estado.pergunta
        )

        estado.metadados[
            "tarefa_evolutiva"
        ] = tarefa

        anterior = self._melhor_experiencia(
            tarefa
        )

        if anterior is None:
            estado.metadados[
                "experiencia_evolutiva"
            ] = ""

            estado.adicionar_info(
                "EvoMAS: nenhuma experiência anterior "
                "para esta tarefa.",
                origem="evomas",
            )

            return estado

        # Guarda explicitamente a melhor estratgia encontrada.
        estado.metadados[
            "melhor_experiencia_evolutiva"
        ] = anterior

        estado.metadados[
            "estrategia_evolutiva"
        ] = anterior.acao

        contexto = (
            "Experiência evolutiva anterior encontrada. "
            f"Resultado={anterior.resultado_novo:.2%}. "
            f"Estratgia que funcionou: {anterior.acao}. "
            f"Aprendizado: {anterior.aprendizado}"
        )

        estado.metadados[
            "experiencia_evolutiva"
        ] = contexto

        estado.adicionar_info(
            (
                "EvoMAS: estratgia anterior recuperada. "
                f"score={anterior.resultado_novo:.2%}"
            ),
            origem="evomas",
        )

        return estado

    def registrar(self, estado) -> Experiencia:
        """
        Registra a execução atual como experiência evolutiva.
        """
        tarefa = self.normalizar_tarefa(
            estado.pergunta
        )

        resultado_novo = self._score_estado(
            estado
        )

        anterior = self._melhor_experiencia(
            tarefa
        )

        if anterior is None:

            resultado_anterior = 0.0
            estado_anterior = "nenhuma experiência anterior"

            melhorou = False

            if resultado_novo > 0:
                aprendizado = (
                    "Primeira execução bem-sucedida "
                    "registrada como referência."
                )
            else:
                aprendizado = (
                    "Primeira execução registrada como falha; "
                    "não deve ser usada como estratégia vencedora."
                )

        else:

            resultado_anterior = (
                anterior.resultado_novo
            )

            estado_anterior = (
                anterior.aprendizado
            )

            avaliacao = (
                AvaliadorEvolutivo.avaliar(
                    resultado_anterior,
                    resultado_novo,
                )
            )

            melhorou = avaliacao[
                "melhorou"
            ]

            if avaliacao["status"] == "melhorou":

                aprendizado = (
                    "A execução atual superou "
                    "a melhor experiência anterior."
                )

            elif avaliacao["status"] == "piorou":

                aprendizado = (
                    "A execução atual piorou em "
                    "relação à melhor experiência anterior."
                )

            else:

                aprendizado = (
                    "A execução atual apresentou "
                    "o mesmo resultado da experiência anterior."
                )

        experiencia = Experiencia(
            tarefa=tarefa,
            acao=self._acao_estado(estado),
            estado_anterior=estado_anterior,
            estado_novo=(
                f"score_evolutivo={resultado_novo:.2%}"
            ),
            resultado_anterior=resultado_anterior,
            resultado_novo=resultado_novo,
            melhorou=melhorou,
            aprendizado=aprendizado,
        )

        self.memoria.adicionar(
            experiencia
        )

        self.memoria.salvar()

        estado.metadados[
            "evomas_registrado"
        ] = True

        estado.metadados[
            "evomas_resultado"
        ] = resultado_novo

        estado.metadados[
            "evomas_melhorou"
        ] = melhorou

        estado.adicionar_info(
            (
                "EvoMAS: experiência registrada "
                f"(score={resultado_novo:.2%}, "
                f"melhorou={melhorou})."
            ),
            origem="evomas",
        )

        return experiencia

    def contexto(
        self,
        quantidade: int = 5,
    ) -> str:
        return self.memoria.contexto(
            quantidade
        )

    def quantidade_experiencias(self) -> int:
        return len(self.memoria)
