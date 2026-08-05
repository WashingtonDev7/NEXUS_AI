from cerebro.pensamento import PensamentoNexus


def teste_pensamento():

    pensamento = PensamentoNexus(
        "Como o NEXUS aprende?"
    )

    estado = pensamento.analisar()

    estado.mostrar()


if __name__ == "__main__":
    teste_pensamento()