from pathlib import Path
import sys

class AgentKBAdapter:

    def __init__(self):
        raiz = Path(__file__).resolve().parent
        agent_kb = raiz / "Agent-KB" / "Agent-KB-GAIA"

        if not agent_kb.exists():
            raise RuntimeError(f"Agent-KB não encontrado: {agent_kb}")

        sys.path.insert(0, str(agent_kb))

        try:
            from examples.open_deep_research.scripts.searcher import FreeSearchProvider
        except Exception as e:
            raise RuntimeError(
                f"Falha carregando FreeSearchProvider do Agent-KB: {e}"
            ) from e

        self.provider = FreeSearchProvider(
            backend="auto",
            max_results=20
        )

    def pesquisar(self, pergunta, quantidade=20):

        if not pergunta:
            return []

        pergunta = str(pergunta).strip()
        quantidade = int(quantidade)

        if quantidade < 1:
            return []

        resultado = self.provider.search(
            pergunta,
            quantidade=quantidade
        )

        if resultado is None:
            return []

        if isinstance(resultado, list):
            return resultado

        return list(resultado)
