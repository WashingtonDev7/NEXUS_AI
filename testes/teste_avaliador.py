from cerebro.pensamento import PensamentoNexus
from cerebro.planejador import PlanejadorNexus
from cerebro.executor import ExecutorNexus
from cerebro.avaliador import AvaliadorNexus


def teste_avaliador():

    pensamento = PensamentoNexus(
    "Como a inteligência artificial pode ajudar a humanidade nos próximos 20 anos?"
)

    estado = pensamento.analisar()

    estado = PlanejadorNexus().criar_plano(estado)

    estado = ExecutorNexus().executar(estado)

    estado = AvaliadorNexus().avaliar(estado)

    estado.mostrar()

    print("Resposta final:")
    print(estado.resposta)


if __name__ == "__main__":
    teste_avaliador()