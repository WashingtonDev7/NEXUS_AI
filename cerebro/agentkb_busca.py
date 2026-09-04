import sys

AGENTKB = r"F:\NEXUS\NEXUS_AI\laboratorio_evolucao\Agent-KB\Agent-KB-GAIA\examples\open_deep_research\scripts"

if AGENTKB not in sys.path:
    sys.path.insert(0, AGENTKB)

from searcher import SearchTool


def pesquisar(pergunta, max_results=20):
    ferramenta = SearchTool(
        search_type="auto",
        serp_num=max_results,
        reflection=False
    )

    return ferramenta.searcher.search(
        query=pergunta,
        quantidade=max_results
    )
