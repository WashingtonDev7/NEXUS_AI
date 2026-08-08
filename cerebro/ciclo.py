from cerebro.pensamento import PensamentoNexus
from cerebro.planejador import PlanejadorNexus
from cerebro.executor import ExecutorNexus
from cerebro.avaliador import AvaliadorNexus
from cerebro.resposta import GeradorResposta

from provedores.roteador import RoteadorIA


class CicloNexus:

    def __init__(self):
        self.roteador = RoteadorIA()

    def processar(self, pergunta):

        print("\n=== CICLO DA NEXUS ===")

        # 1. Pensamento
        pensamento = PensamentoNexus(pergunta)
        estado = pensamento.analisar()

        # 2. Planejamento
        planejador = PlanejadorNexus()
        estado = planejador.criar_plano(estado)

        # 3. Escolha do recurso
        recurso = self.roteador.decidir_recurso(pergunta)

        print(f"Recurso escolhido: {recurso}")

        # 4. Execução
        # O Executor é responsável por executar
        # pesquisa, coleta e processamento.
        executor = ExecutorNexus()
        estado = executor.executar(estado)

        # 5. Avaliação
        avaliador = AvaliadorNexus()
        estado = avaliador.avaliar(estado)

        # 6. Geração da resposta
        gerador = GeradorResposta()
        estado = gerador.gerar(estado)

        return estado.resposta



