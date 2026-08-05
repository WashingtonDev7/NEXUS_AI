from cerebro.pensamento import PensamentoNexus
from cerebro.planejador import PlanejadorNexus


def teste_planejador():

    pensamento = PensamentoNexus(
        "Pesquisar a versão do Python"
    )

    estado = pensamento.analisar()

    planejador = PlanejadorNexus()

    estado = planejador.criar_plano(estado)

    estado.mostrar()


if __name__ == "__main__":
    teste_planejador()