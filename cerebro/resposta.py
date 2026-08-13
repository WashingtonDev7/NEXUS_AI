class RespostaNexus:

    def gerar(self, estado):

        if not estado:
            return "Não foi possível gerar uma resposta."

        informacoes = estado.informacoes

        for informacao in informacoes:

            if not isinstance(informacao, dict):
                continue

            if informacao.get("tipo") == "analise":

                resposta_extraida = informacao.get(
                    "resposta_extraida"
                )

                if resposta_extraida is not None:

                    if (
                        estado.compreensao
                        and estado.compreensao.get("entidade") == "terra"
                        and estado.compreensao.get("objeto") == "idade"
                    ):

                        anos = int(resposta_extraida)

                        bilhoes = anos / 1_000_000_000

                        return (
                            f"A Terra tem aproximadamente "
                            f"{bilhoes:.2f} bilhões de anos."
                        )

                evidencias = informacao.get(
                    "evidencias",
                    []
                )

                if evidencias:

                    return (
                        "Encontrei informações relevantes: "
                        + "; ".join(
                            str(evidencia)
                            for evidencia in evidencias
                        )
                    )

        return (
            "Não encontrei informações suficientes "
            "para gerar uma resposta."
        )
