"""
Scanner do Pipeline da NEXUS_AI.

Registra quais componentes participaram de cada execução.
Não altera a lógica de decisão nem de geração de resposta.
"""

from datetime import datetime


class ScannerPipeline:

    ETAPAS = [
        "decisor",
        "memoria",
        "conhecimento_local",
        "chromadb",
        "agent_kb",
        "internet",
        "evomas",
        "executor",
        "dspy",
        "deephat",
        "resposta",
    ]

    def __init__(self):
        self.resetar()

    def resetar(self):
        self.etapas = {}

        for etapa in self.ETAPAS:
            self.etapas[etapa] = {
                "status": "nao_executado",
                "detalhe": "",
            }

        self.inicio = datetime.now()

    def registrar(
        self,
        etapa: str,
        status: str = "executado",
        detalhe: str = "",
    ):
        etapa = etapa.lower().strip()

        if etapa not in self.etapas:
            self.etapas[etapa] = {
                "status": status,
                "detalhe": detalhe,
            }
        else:
            self.etapas[etapa]["status"] = status
            self.etapas[etapa]["detalhe"] = detalhe

    def executar(self, etapa: str, detalhe: str = ""):
        self.registrar(
            etapa,
            "executado",
            detalhe,
        )

    def encontrado(self, etapa: str, detalhe: str = ""):
        self.registrar(
            etapa,
            "encontrado",
            detalhe,
        )

    def vazio(self, etapa: str, detalhe: str = ""):
        self.registrar(
            etapa,
            "sem_resultado",
            detalhe,
        )

    def erro(self, etapa: str, detalhe: str = ""):
        self.registrar(
            etapa,
            "erro",
            detalhe,
        )

    def nao_executado(self, etapa: str, detalhe: str = ""):
        self.registrar(
            etapa,
            "nao_executado",
            detalhe,
        )

    def anexar_estado(self, estado):
        if not hasattr(estado, "metadados"):
            estado.metadados = {}

        estado.metadados["scanner_pipeline"] = self.etapas

    def resumo(self):
        linhas = []

        linhas.append("")
        linhas.append(" MAPA DO PIPELINE DA NEXUS ")

        nomes = {
            "decisor": "Decisor",
            "memoria": "Memória tradicional",
            "conhecimento_local": "Conhecimento local",
            "chromadb": "ChromaDB / RAG",
            "agent_kb": "Agent-KB",
            "internet": "Internet",
            "evomas": "EvoMAS",
            "executor": "Executor",
            "dspy": "DSPy",
            "deephat": "DeepHat",
            "resposta": "Resposta",
        }

        simbolos = {
            "executado": "",
            "encontrado": "",
            "sem_resultado": "",
            "nao_executado": "",
            "erro": "",
        }

        for etapa in self.ETAPAS:

            dados = self.etapas.get(etapa, {})

            status = dados.get(
                "status",
                "nao_executado",
            )

            simbolo = simbolos.get(
                status,
                "?",
            )

            nome = nomes.get(
                etapa,
                etapa,
            )

            detalhe = dados.get(
                "detalhe",
                "",
            )

            linha = f" {simbolo} {nome:<22}"

            if detalhe:
                linha += f" {detalhe}"

            linhas.append(
                linha[:45].ljust(45) + ""
            )

        linhas.append(
            ""
        )

        return "\n".join(linhas)
