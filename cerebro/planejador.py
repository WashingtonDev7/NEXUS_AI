class PlanejadorNexus:

    def criar_plano(self, estado):

        pergunta = estado.pergunta.lower()

        palavras_pesquisa = [
            "pesquisar",
            "pesquise",
            "pesquisa",
            "o que é",
            "quem é",
            "como funciona",
            "qual é",
            "versão",
            "hoje",
            "atualmente",
            "notícia",
            "notícias"
        ]

        precisa_pesquisar = any(
            termo in pergunta
            for termo in palavras_pesquisa
        )

        if precisa_pesquisar:

            estado.plano.append(
                "Usar módulo de internet"
            )

        else:

            estado.plano.append(
                "Analisar conhecimento interno"
            )

        return estado