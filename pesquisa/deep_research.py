"""
Deep Research da NEXUS_AI.

Fluxo:
Agent-KB
    ↓
Planejamento da pesquisa
    ↓
Buscador NEXUS
    ↓
Deduplicação
    ↓
Coleta de fontes
    ↓
Contexto estruturado
    ↓
DSPy + DeepHat
"""

from typing import Dict

from internet.buscador import pesquisar
from internet.coletor import coletar
from memoria.agent_kb import buscar_experiencia


class DeepResearchNexus:

    def __init__(
        self,
        max_results: int = 20,
        max_sources: int = 8,
        max_chars_per_source: int = 3000
    ):
        self.max_results = max_results
        self.max_sources = max_sources
        self.max_chars_per_source = max_chars_per_source

    def pesquisar(self, pergunta: str) -> Dict:

        print()
        print("========================================")
        print("       NEXUS DEEP RESEARCH")
        print("========================================")

        # =====================================================
        # 1. AGENT-KB
        # =====================================================

        print("  → Consultando Agent-KB...")

        experiencia = []

        try:
            experiencia = buscar_experiencia(pergunta, 3)

            print(
                f"  → Agent-KB retornou "
                f"{len(experiencia)} experiência(s)."
            )

        except Exception as erro:
            print(
                f"  → Agent-KB indisponível: {erro}"
            )

        # =====================================================
        # 2. BUSCA NEXUS
        # =====================================================

        print("  → Executando buscador da NEXUS...")

        try:
            links = pesquisar(
                pergunta,
                max_results=self.max_results
            )

        except Exception as erro:
            print(
                f"  → Erro no buscador: {erro}"
            )

            return {
                "links": [],
                "fontes": [],
                "contexto": "",
                "experiencia": experiencia
            }

        if not links:
            print("  → Nenhum resultado encontrado.")

            return {
                "links": [],
                "fontes": [],
                "contexto": "",
                "experiencia": experiencia
            }

        # =====================================================
        # 3. DEDUPLICAÇÃO
        # =====================================================

        links_unicos = []
        vistos = set()

        for link in links:

            if not link:
                continue

            link = str(link).strip()

            if link in vistos:
                continue

            vistos.add(link)
            links_unicos.append(link)

        print(
            f"  → {len(links_unicos)} links únicos encontrados."
        )

        # =====================================================
        # 4. COLETA DE FONTES
        # =====================================================

        fontes = []

        limite = min(
            len(links_unicos),
            self.max_sources
        )

        for i, link in enumerate(
            links_unicos[:self.max_sources],
            1
        ):

            print(
                f"  → Coletando fonte "
                f"{i}/{limite}"
            )

            try:

                conteudo = coletar(link)

                if not conteudo:
                    continue

                conteudo = str(conteudo).strip()

                if len(conteudo) < 150:
                    continue

                fontes.append({
                    "url": link,
                    "conteudo": conteudo[
                        :self.max_chars_per_source
                    ]
                })

            except Exception as erro:

                print(
                    f"     Falha: {erro}"
                )

        print(
            f"  → Fontes coletadas: {len(fontes)}"
        )

        # =====================================================
        # 5. CONTEXTO ESTRUTURADO
        # =====================================================

        blocos = []

        for i, fonte in enumerate(fontes, 1):

            blocos.append(
                f"""
=== FONTE {i} ===

URL:
{fonte["url"]}

CONTEÚDO:
{fonte["conteudo"]}

=== FIM DA FONTE {i} ===
"""
            )

        contexto = "\n".join(blocos)

        return {
            "links": links_unicos,
            "fontes": fontes,
            "contexto": contexto,
            "experiencia": experiencia
        }
