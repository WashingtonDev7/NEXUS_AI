"""
Buscador Tavily da NEXUS_AI.

Usa a API oficial do Tavily.
A chave  lida de TAVILY_API_KEY.
"""

import os
from typing import Any, Dict, List

import requests


class BuscadorTavily:
    """Cliente simples da API de busca do Tavily."""

    URL = "https://api.tavily.com/search"

    def __init__(self):
        self.api_key = os.getenv("TAVILY_API_KEY")
        self._disponivel = None

    def disponivel(self) -> bool:
        """Verifica se a chave est configurada e se a API responde."""
        if self._disponivel is not None:
            return self._disponivel

        if not self.api_key:
            print("   Tavily: TAVILY_API_KEY não configurada.")
            self._disponivel = False
            return False

        try:
            response = requests.post(
                self.URL,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "query": "teste",
                    "search_depth": "basic",
                    "topic": "general",
                    "max_results": 1,
                },
                timeout=15,
            )

            self._disponivel = response.status_code == 200

            if self._disponivel:
                print("   Tavily disponvel.")
            else:
                print(
                    f"   Tavily indisponvel: "
                    f"HTTP {response.status_code}"
                )

            return self._disponivel

        except requests.RequestException as erro:
            print(f"   Tavily erro de conexão: {erro}")
            self._disponivel = False
            return False

    def pesquisar(
        self,
        query: str,
        max_results: int = 5,
    ) -> List[Dict[str, Any]]:
        """Executa uma busca no Tavily."""
        if not self.disponivel():
            return []

        try:
            response = requests.post(
                self.URL,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "query": query,
                    "search_depth": "basic",
                    "topic": "general",
                    "max_results": max_results,
                },
                timeout=20,
            )

            if response.status_code != 200:
                print(
                    f"   Tavily erro: HTTP {response.status_code}"
                )
                return []

            dados = response.json()

            resultados = []

            for item in dados.get("results", []):
                url = item.get("url")

                if not url:
                    continue

                resultados.append(
                    {
                        "title": item.get(
                            "title",
                            "Sem ttulo",
                        ),
                        "url": url,
                        "description": item.get(
                            "content",
                            "",
                        ),
                        "engine": "tavily",
                        "score": item.get(
                            "score"
                        ),
                    }
                )

            return resultados[:max_results]

        except requests.RequestException as erro:
            print(f"   Tavily erro: {erro}")
            return []

        except ValueError as erro:
            print(f"   Tavily JSON invlido: {erro}")
            return []

    def pesquisar_links(
        self,
        query: str,
        max_results: int = 5,
    ) -> List[str]:
        """Retorna somente as URLs."""
        return [
            item["url"]
            for item in self.pesquisar(
                query,
                max_results,
            )
            if item.get("url")
        ]


buscador = BuscadorTavily()


def pesquisar_tavily(
    query: str,
    max_results: int = 5,
) -> List[str]:
    """Funão compatvel com o buscador da NEXUS."""
    return buscador.pesquisar_links(
        query,
        max_results,
    )
