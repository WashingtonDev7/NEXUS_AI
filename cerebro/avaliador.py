class AvaliadorNexus:

    def avaliar(self, estado):

        if len(estado.informacoes) > 0:
            estado.resposta = (
                "Processo concluído com informações geradas."
            )

            estado.confianca += 20

        else:
            estado.resposta = (
                "Não foram encontradas informações suficientes."
            )

        return estado