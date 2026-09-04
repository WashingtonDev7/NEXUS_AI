"""
Avaliador da NEXUS.

Calcula a confiança da execução atual.

Importante:
- Não acumula confiança de execuções anteriores.
- Não recebe bônus simplesmente por passar pelo pipeline.
- A avaliação ocorre depois da resposta final ser produzida.
"""

from cerebro.estado import EstadoPensamento


class AvaliadorNexus:

    def avaliar(
        self,
        estado: EstadoPensamento
    ) -> EstadoPensamento:

        pontos = 0.0

        resposta = (
            str(getattr(estado, "resposta", "") or "")
            .strip()
        )

        informacoes = getattr(
            estado,
            "informacoes",
            []
        ) or []

        fontes = getattr(
            estado,
            "fontes",
            []
        ) or []

        intencao = getattr(
            estado,
            "intencao",
            ""
        )

        # ----------------------------------------------------
        # RESPOSTA
        # ----------------------------------------------------

        if len(resposta) > 20:
            pontos += 40

        elif informacoes:
            pontos += 20

        # ----------------------------------------------------
        # FONTES PARA PESQUISA
        # ----------------------------------------------------

        if intencao == "pesquisa":

            if fontes:
                pontos += 25
            else:
                pontos -= 10

        # ----------------------------------------------------
        # INFORMACOES UTEIS
        # ----------------------------------------------------

        infos_uteis = [
            i for i in informacoes
            if not str(i).startswith("[pensamento]")
            and not str(i).startswith("[planejador]")
            and "Chamando módulo" not in str(i)
        ]

        if len(infos_uteis) >= 1:
            pontos += 15

        if len(infos_uteis) >= 2:
            pontos += 10

        # ----------------------------------------------------
        # RESPOSTA GENERICA
        # ----------------------------------------------------

        genericas = [
            "não encontrei",
            "nao encontrei",
            "não foram encontradas",
            "nao foram encontradas",
            "processamento concluído",
            "processamento concluido",
            "não sei",
            "nao sei",
            "não consegui processar",
            "nao consegui processar"
        ]

        if resposta and any(
            g in resposta.lower()
            for g in genericas
        ):
            pontos -= 15

        # ----------------------------------------------------
        # CONFIANCA FINAL
        # ----------------------------------------------------

        estado.confianca = max(
            0.0,
            min(100.0, pontos)
        )

        estado.adicionar_info(
            f"Avaliação final de confiança: "
            f"{estado.confianca:.1f}%",
            origem="avaliador"
        )

        return estado