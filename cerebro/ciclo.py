from cerebro.percepcao import Percepcao
from cerebro.compreensao import Compreensao
from cerebro.pensamento import PensamentoNexus
from cerebro.planejador import PlanejadorNexus
from cerebro.executor import ExecutorNexus
from cerebro.avaliador import AvaliadorNexus
from cerebro.resposta import GeradorResposta

from provedores.roteador import RoteadorIA


class CicloNexus:

    def __init__(self):
        self.roteador = RoteadorIA()
        self.percepcao = Percepcao()
        self.compreensao = Compreensao()

    def processar(self, pergunta):

        print("\n=== CICLO DA NEXUS ===")

        # 1. Percepção
        percepcao = self.percepcao.processar(pergunta)

        print(f"Percepção: {percepcao}")

        # 2. Compreensão semântica
        compreensao = self.compreensao.analisar(percepcao)

        print(f"Compreensão: {compreensao}")

        # 3. Pensamento
        pensamento = PensamentoNexus(pergunta)
        estado = pensamento.analisar()

        # Guardar percepção e compreensão no estado
        estado.percepcao = percepcao
        estado.compreensao = compreensao

        # 4. Planejamento
        planejador = PlanejadorNexus()
        estado = planejador.criar_plano(estado)

        print("\n=== PLANO DA NEXUS ===")

        for numero, etapa in enumerate(estado.plano, 1):
            print(f"{numero}. {etapa}")

        print("=== FIM DO PLANO ===")

        # 5. Escolha do recurso
        recurso = self.roteador.decidir_recurso(pergunta)
        provedor = self.roteador.escolher(pergunta)

        print(f"\nRecurso escolhido: {recurso}")

        # 6. Execução
        executor = ExecutorNexus()
        estado = executor.executar(estado, provedor)

        # 7. Avaliação
        avaliador = AvaliadorNexus()
        estado = avaliador.avaliar(estado)

        # 8. Geração da resposta
        gerador = GeradorResposta()
        estado = gerador.gerar(estado)

        return estado.resposta
