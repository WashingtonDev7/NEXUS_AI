import os
import sys

BASE = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "laboratorio_evolucao",
        "Agent-KB",
        "Agent-KB-GAIA",
        "examples",
        "open_deep_research"
    )
)

if BASE not in sys.path:
    sys.path.insert(0, BASE)

from agent_kb.agent_kb_retrieval import AKB_Manager


class NexusAgentKB:

    def __init__(self):
        self.manager = None
        self.carregado = False

    def carregar(self):

        if self.manager is not None:
            return self.manager

        print("  → Carregando Agent-KB...")

        knowledge_base = os.path.join(
            BASE,
            "agent_kb",
            "knowledge_base.json"
        )

        self.manager = AKB_Manager(
            json_file_paths=[knowledge_base]
        )

        self.carregado = True

        print("  → Agent-KB carregado.")
        print(
            f"  → Workflows disponíveis: "
            f"{len(self.manager.knowledge_base.workflows)}"
        )

        return self.manager

    def buscar(
        self,
        pergunta,
        top_k=5
    ):

        try:

            manager = self.carregar()

            resultados = manager.hybrid_search(
                query=pergunta,
                top_k=top_k,
                weights={
                    "text": 0.5,
                    "semantic": 0.5
                }
            )

            return resultados

        except Exception as erro:

            print(
                f"  → Agent-KB indisponível: {erro}"
            )

            return []


_agent_kb = NexusAgentKB()


def buscar_experiencia(
    pergunta,
    top_k=5
):

    return _agent_kb.buscar(
        pergunta,
        top_k
    )
