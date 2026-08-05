class PlanejadorNexus:

    def criar_plano(self, estado):

        if "pesquisar" in estado.pergunta.lower():
            estado.plano.append(
                "Usar módulo de internet"
            )
        else:
            estado.plano.append(
                "Analisar conhecimento interno"
            )

        return estado