"""
Ciclo principal de processamento da NEXUS_AI.
Orquestra: Percepção → Compreensão → Memória → Plano → Execução → Avaliação → Resposta
"""

from cerebro.pensamento import PensamentoNexus
from cerebro.planejador import PlanejadorNexus
from cerebro.executor import ExecutorNexus
from cerebro.avaliador import AvaliadorNexus
from cerebro.resposta import GeradorResposta
from memoria.memoria import buscar_aproximado


class CicloNexus:

    def __init__(self):
        self.executor = ExecutorNexus()
        self.planejador = PlanejadorNexus()
        self.avaliador = AvaliadorNexus()
        self.gerador = GeradorResposta()

    def processar(self, pergunta: str) -> str:
        print("\n=== CICLO DA NEXUS ===")

        # 1. Pensamento (percepção + compreensão)
        pensamento = PensamentoNexus(pergunta)
        estado = pensamento.analisar()
        print(f"Intenção : {estado.intencao}")
        print(f"Objetivo : {estado.objetivo}")

        # 2. Atalho de memória (se for busca direta e já tiver resposta boa)
        if estado.intencao == "memoria_buscar":
            memoria = buscar_aproximado(pergunta)
            if memoria and memoria != "Não encontrei essa informação.":
                print("Memória encontrada (atalho)!")
                return memoria

        # 3. Planejamento
        estado = self.planejador.criar_plano(estado)
        print(f"Plano    : {estado.plano}")

        # 4. Execução
        estado = self.executor.executar(estado)

        # 5. Avaliação
        estado = self.avaliador.avaliar(estado)

        # 6. Geração da resposta final
        estado = self.gerador.gerar(estado)

        print(f"Confiança: {estado.confianca:.1f}%")
        print("======================\n")

        return estado.resposta or "Não consegui processar sua solicitação."
