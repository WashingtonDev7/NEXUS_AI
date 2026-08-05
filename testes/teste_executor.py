from cerebro.pensamento import PensamentoNexus
from cerebro.planejador import PlanejadorNexus
from cerebro.executor import ExecutorNexus
from cerebro.resposta import GeradorResposta


def teste_executor():

    pensamento = PensamentoNexus(
        "Pesquisar a versão do Python"
    )

    estado = pensamento.analisar()

    planejador = PlanejadorNexus()
    estado = planejador.criar_plano(estado)

    executor = ExecutorNexus()
    estado = executor.executar(estado)

    resposta = GeradorResposta()
    estado = resposta.gerar(estado)

    estado.mostrar()

    print("\n=== RESPOSTA FINAL DO NEXUS ===")
    print(estado.resposta)


if __name__ == "__main__":
    teste_executor()