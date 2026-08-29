"""
Buscador principal da NEXUS_AI.

Prioridade:
1. Tavily
2. Bing

SearXNG removido do fluxo principal.
"""

import os
from typing import List

import requests


TAVILY_URL = "https://api.tavily.com/search"


def pesquisar_tavily(
    query: str,
    max_results: int = 5,
) -> List[str]:
    """Pesquisa na Tavily e retorna somente URLs vlidas."""

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        print("   Tavily: TAVILY_API_KEY não encontrada.")
        return []

    try:
        response = requests.post(
            TAVILY_URL,
            json={
                "api_key": api_key,
                "query": query,
                "max_results": max_results,
                "search_depth": "basic",
                "include_answer": False,
                "include_raw_content": False,
                "include_images": False,
            },
            timeout=15,
        )

        if response.status_code != 200:
            print(
                f"   Tavily: HTTP {response.status_code}"
            )
            return []

        dados = response.json()

        resultados = []

        for item in dados.get("results", []):
            url = item.get("url")

            if url:
                resultados.append(url)

        return resultados[:max_results]

    except requests.exceptions.Timeout:
        print("   Tavily: timeout.")
        return []

    except requests.exceptions.RequestException as erro:
        print(f"   Tavily erro de conexão: {erro}")
        return []

    except Exception as erro:
        print(f"   Tavily erro: {erro}")
        return []


def pesquisar(
    query: str,
    max_results: int = 5,
) -> List[str]:
    """
    Busca principal da NEXUS_AI.

    Tavily  o mecanismo principal.
    Bing permanece como fallback.
    """

    print(f"NEXUS pesquisando: {query}")

    # ==========================================================
    # 1. TAVILY
    # ==========================================================

    print("   Consultando Tavily...")

    resultados = pesquisar_tavily(
        query,
        max_results,
    )

    if resultados:
        print(
            f"   Tavily encontrou "
            f"{len(resultados)} resultado(s)"
        )
        return resultados

    print("   Tavily não encontrou resultados.")

    # ==========================================================
    # 2. BING  FALLBACK
    # ==========================================================

    print("   Fallback para Bing...")

    try:
        from internet.buscador_bing import pesquisar_bing

        resultados = pesquisar_bing(
            query,
            max_results,
        )

        if resultados:
            print(
                f"   Bing encontrou "
                f"{len(resultados)} resultado(s)"
            )

        return resultados

    except Exception as erro:
        print(f"   Bing erro: {erro}")
        return []
