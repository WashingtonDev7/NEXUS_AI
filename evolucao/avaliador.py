"""
Avaliador do ciclo evolutivo da NEXUS_AI.

Compara resultados de tentativas e determina se houve melhoria.
"""


class AvaliadorEvolutivo:
    """Avalia o resultado de uma tentativa evolutiva."""

    @staticmethod
    def avaliar(resultado_anterior: float, resultado_novo: float) -> dict:
        """
        Compara dois resultados.

        Args:
            resultado_anterior: Resultado antes da tentativa.
            resultado_novo: Resultado depois da tentativa.

        Returns:
            Dicionário com a avaliação da evolução.
        """

        diferenca = resultado_novo - resultado_anterior

        if diferenca > 0:
            status = "melhorou"
        elif diferenca < 0:
            status = "piorou"
        else:
            status = "igual"

        return {
            "resultado_anterior": resultado_anterior,
            "resultado_novo": resultado_novo,
            "diferenca": diferenca,
            "melhorou": diferenca > 0,
            "piorou": diferenca < 0,
            "status": status,
        }

    @staticmethod
    def resumo(avaliacao: dict) -> str:
        """Gera um resumo humano da avaliação."""

        anterior = avaliacao["resultado_anterior"]
        novo = avaliacao["resultado_novo"]
        diferenca = avaliacao["diferenca"]
        status = avaliacao["status"]

        return (
            f"Resultado: {anterior:.2%} → {novo:.2%} | "
            f"Variação: {diferenca:+.2%} | "
            f"Status: {status.upper()}"
        )