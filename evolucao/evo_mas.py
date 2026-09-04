"""
EvoMAS - Núcleo evolutivo da NEXUS_AI.

O EvoMAS registra experiências e compara resultados.
O score evolutivo não é simplesmente confiança/100.
"""

from .experiencia import Experiencia
from .memoria_evolutiva import MemoriaEvolutiva
from .prompt_evolver import prompt_evolver


class EvoMAS:

    def __init__(self):

        self.memoria = MemoriaEvolutiva()

        self.geracao = 0

        self.melhor_score = 0.0

    def normalizar_tarefa(
        self,
        tarefa: str
    ) -> str:

        return " ".join(
            str(tarefa or "")
            .strip()
            .lower()
            .split()
        )

    # ========================================================
    # SCORE EVOLUTIVO
    # ========================================================

    def _score_estado(
        self,
        estado
    ) -> float:

        resposta = str(
            getattr(
                estado,
                "resposta",
                ""
            ) or ""
        ).strip()

        if not resposta:
            return 0.0

        resposta_lower = resposta.lower()

        falhas = [
            "no momento não consegui gerar uma resposta",
            "no momento nao consegui gerar uma resposta",
            "não consegui processar",
            "nao consegui processar",
            "não foi possível",
            "nao foi possivel"
        ]

        if any(
            falha in resposta_lower
            for falha in falhas
        ):
            return 0.0

        # ----------------------------------------------------
        # COMPONENTES DO RESULTADO
        # ----------------------------------------------------

        score = 0.0

        # Resposta válida.
        if len(resposta) > 20:
            score += 0.40

        # Informações úteis.
        informacoes = getattr(
            estado,
            "informacoes",
            []
        ) or []

        infos_uteis = [
            i for i in informacoes
            if not str(i).startswith("[pensamento]")
            and not str(i).startswith("[planejador]")
            and "Chamando módulo" not in str(i)
        ]

        if infos_uteis:
            score += 0.20

        if len(infos_uteis) >= 2:
            score += 0.10

        # Pesquisa com fontes.
        intencao = getattr(
            estado,
            "intencao",
            ""
        )

        fontes = getattr(
            estado,
            "fontes",
            []
        ) or []

        if intencao == "pesquisa":

            if fontes:
                score += 0.30

            else:
                score -= 0.20

        # Resultado válido.
        return max(
            0.0,
            min(1.0, score)
        )

    # ========================================================
    # ACAO
    # ========================================================

    def _acao_estado(
        self,
        estado
    ) -> str:

        decisao = getattr(
            estado,
            "decisao",
            None
        )

        if decisao is None:
            return "origem=desconhecida; motivo="

        origem = getattr(
            decisao,
            "origem",
            "desconhecida"
        )

        motivo = getattr(
            decisao,
            "motivo",
            ""
        )

        return (
            f"origem={origem}; "
            f"motivo={motivo}"
        )

    # ========================================================
    # ORIENTACAO
    # ========================================================

    def orientar(
        self,
        estado
    ):

        tarefa = self.normalizar_tarefa(
            getattr(
                estado,
                "pergunta",
                ""
            )
        )

        todas = self.memoria.todas()

        candidatas = [
            e
            for e in todas
            if self.normalizar_tarefa(
                e.tarefa
            ) == tarefa
        ]

        if candidatas:

            melhor = max(
                candidatas,
                key=lambda e: e.resultado_novo
            )

            if melhor.resultado_novo > 0:

                contexto = (
                    "Experiência anterior "
                    "bem-sucedida:\n"
                    f"Resultado: "
                    f"{melhor.resultado_novo:.2%}\n"
                    f"Aprendizado: "
                    f"{melhor.aprendizado}"
                )

                estado.metadados[
                    "experiencia_evolutiva"
                ] = contexto

                print(
                    "   EvoMAS: usando melhor "
                    "experiência "
                    f"(score: "
                    f"{melhor.resultado_novo:.2%})"
                )

        return estado

    # ========================================================
    # REGISTRO
    # ========================================================

    def registrar(
        self,
        estado
    ) -> Experiencia:

        tarefa = self.normalizar_tarefa(
            getattr(
                estado,
                "pergunta",
                ""
            )
        )

        score = self._score_estado(
            estado
        )

        todas = self.memoria.todas()

        anteriores = [
            e
            for e in todas
            if self.normalizar_tarefa(
                e.tarefa
            ) == tarefa
        ]

        anterior = (
            max(
                anteriores,
                key=lambda e: e.resultado_novo
            )
            if anteriores
            else None
        )

        resultado_anterior = (
            anterior.resultado_novo
            if anterior
            else 0.0
        )

        melhorou = (
            score > resultado_anterior
        )

        if melhorou:

            self.geracao += 1

            self.melhor_score = max(
                self.melhor_score,
                score
            )

        experiencia = Experiencia(
            tarefa=tarefa,

            acao=self._acao_estado(
                estado
            ),

            estado_anterior=(
                anterior.aprendizado
                if anterior
                else "nenhuma experiência"
            ),

            estado_novo=(
                f"score={score:.2%}"
            ),

            resultado_anterior=(
                resultado_anterior
            ),

            resultado_novo=score,

            melhorou=melhorou,

            aprendizado=self._gerar_aprendizado(
                score,
                resultado_anterior
            )
        )

        self.memoria.adicionar(
            experiencia
        )

        self.memoria.salvar()

        return experiencia

    # ========================================================
    # APRENDIZADO
    # ========================================================

    def _gerar_aprendizado(
        self,
        score: float,
        anterior: float
    ) -> str:

        if score > anterior:

            return (
                "A execução atual superou "
                "a melhor experiência anterior."
            )

        if score == anterior:

            return (
                "A execução atual manteve "
                "o mesmo resultado."
            )

        return (
            "A execução atual piorou "
            "em relação à experiência anterior."
        )

    # ========================================================
    # PROMPTS
    # ========================================================

    def evoluir_prompt(
        self,
        template_name: str,
        prompt_usado: str,
        score: float
    ):

        return prompt_evolver.record_feedback(
            template_name,
            prompt_usado,
            score
        )

    def get_prompt(
        self,
        template_name: str,
        default: str
    ) -> str:

        return prompt_evolver.get_prompt(
            template_name,
            default
        )