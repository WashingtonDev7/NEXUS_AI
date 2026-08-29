"""
Ciclo principal de processamento da NEXUS_AI.
Orquestra: Percepção → Compreensão → Decisão → Memória → Plano → Execução → Avaliação → Resposta
"""

from cerebro.pensamento import PensamentoNexus
from cerebro.planejador import PlanejadorNexus
from cerebro.executor import ExecutorNexus
from cerebro.avaliador import AvaliadorNexus
from cerebro.resposta import GeradorResposta
from cerebro.decisor import DecisorNexus
from memoria.memoria import buscar_aproximado
from evolucao.evo_mas import EvoMAS


class CicloNexus:

    def __init__(self):
        self.executor = ExecutorNexus()
        self.planejador = PlanejadorNexus()
        self.avaliador = AvaliadorNexus()
        self.gerador = GeradorResposta()
        self.decisor = DecisorNexus()
        self.evomas = EvoMAS()

    def processar(self, pergunta: str) -> str:
        print("\n=== CICLO DA NEXUS ===")

        # 1. Pensamento
        pensamento = PensamentoNexus(pergunta)
        estado = pensamento.analisar()

        print(f"Intenção : {estado.intencao}")
        print(f"Objetivo : {estado.objetivo}")

        # 2. Decisão
        decisao = self.decisor.decidir(estado)

        print(f"Decisão  : {decisao.origem}")
        print(f"Motivo   : {decisao.motivo}")

        # Guarda a decisão no estado
        estado.decisao = decisao

        # 3. Atalho de memória
        if estado.intencao == "memoria_buscar":
            memoria = buscar_aproximado(pergunta)

            if memoria and memoria != "Não encontrei essa informação.":
                print("Memória encontrada (atalho)!")
                return memoria

        # 4. Planejamento
        estado = self.planejador.criar_plano(estado)
        print(f"Plano    : {estado.plano}")

        # 4.5. Orientação pelo histórico evolutivo
        estado = self.evomas.orientar(estado)


        # 5. Execução
        estado = self.executor.executar(estado)

        # 6. Avaliação
        estado = self.avaliador.avaliar(estado)

        # 6.5. Registro da experiência evolutiva
        experiencia = self.evomas.registrar(estado)
        print(
            f"   EvoMAS: experiência registrada | "
            f"score={experiencia.resultado_novo:.2%} | "
            f"melhorou={experiencia.melhorou}"
        )

        # 7. Resposta
        estado = self.gerador.gerar(estado)

        print(f"Confiança: {estado.confianca:.1f}%")
        print("======================\n")

        return estado.resposta or "Não consegui processar sua solicitação."
