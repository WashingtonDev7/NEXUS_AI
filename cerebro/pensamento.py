from cerebro.estado import EstadoPensamento


class PensamentoNexus:
    def __init__(self, pergunta):
        self.estado = EstadoPensamento(pergunta)

    def analisar(self):
        self.estado.objetivo = "Entender e resolver a pergunta"

        self.estado.plano.append(
            "Analisar a pergunta recebida"
        )

        self.estado.informacoes.append(
            "Pensamento inicial criado"
        )

        self.estado.confianca = 10

        return self.estado
