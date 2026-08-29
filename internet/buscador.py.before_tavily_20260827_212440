"""
Buscador da NEXUS_AI.

Estratégia:
1. SearXNG local como motor principal.
2. Bing como fallback.
3. Retorna uma lista de URLs.
"""

import urllib.parse

import requests
from bs4 import BeautifulSoup


USER_AGENT = (
    "NEXUS_AI/2.0 "
    "(Mozilla/5.0 X11; Linux x86_64 "
    "AppleWebKit/537.36 "
    "Chrome/120.0.0.0 Safari/537.36)"
)

SEARXNG_URL = "http://localhost:8080/search"


def _buscar_searxng(pergunta: str, max_results: int) -> list:
    """Pesquisa no SearXNG local usando a API JSON."""

    try:
        resposta = requests.get(
            SEARXNG_URL,
            params={
                "q": pergunta,
                "format": "json",
            },
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json",
            },
            timeout=20,
        )

        print(
            f"  → SearXNG: HTTP {resposta.status_code}"
        )

        if resposta.status_code != 200:
            return []

        dados = resposta.json()

        resultados = dados.get("results", [])

        links = []

        for resultado in resultados:
            link = resultado.get("url")

            if not link:
                continue

            if (
                link.startswith("http")
                and link not in links
            ):
                links.append(link)

            if len(links) >= max_results:
                break

        return links

    except requests.RequestException as erro:
        print(
            f"  → Erro SearXNG: {erro}"
        )
        return []

    except ValueError as erro:
        print(
            f"  → SearXNG retornou JSON inválido: {erro}"
        )
        return []

    except Exception as erro:
        print(
            f"  → Erro inesperado no SearXNG: {erro}"
        )
        return []


def _buscar_bing(pergunta: str, max_results: int) -> list:
    """Fallback usando Bing."""

    consulta = urllib.parse.quote_plus(pergunta)

    url = (
        "https://www.bing.com/search"
        f"?q={consulta}"
    )

    try:
        resposta = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=12,
        )

        print(
            f"  → Bing: HTTP {resposta.status_code}"
        )

        if resposta.status_code != 200:
            return []

        sopa = BeautifulSoup(
            resposta.text,
            "html.parser",
        )

        links = []

        for resultado in sopa.select(
            "li.b_algo h2 a"
        ):
            link = resultado.get("href")

            if not link:
                continue

            if (
                link.startswith("http")
                and link not in links
            ):
                links.append(link)

            if len(links) >= max_results:
                break

        return links

    except Exception as erro:
        print(
            f"  → Erro Bing: {erro}"
        )
        return []


def pesquisar(
    pergunta: str,
    max_results: int = 5,
) -> list:
    """
    Pesquisa na internet.

    SearXNG local é o motor principal.
    Bing funciona como fallback.
    """

    print(
        f"NEXUS pesquisando: {pergunta}"
    )

    # ==========================================
    # 1. SEARXNG LOCAL
    # ==========================================

    print(
        "  → Consultando SearXNG local..."
    )

    links = _buscar_searxng(
        pergunta,
        max_results,
    )

    if links:
        print(
            f"  → SearXNG encontrou "
            f"{len(links)} resultado(s)."
        )

        return links

    print(
        "  → SearXNG não encontrou resultados."
    )

    # ==========================================
    # 2. BING — FALLBACK
    # ==========================================

    print(
        "  → Tentando Bing..."
    )

    links = _buscar_bing(
        pergunta,
        max_results,
    )

    if links:
        print(
            f"  → Bing encontrou "
            f"{len(links)} resultado(s)."
        )

        return links

    print(
        "  → Nenhum buscador encontrou resultados."
    )

    return []


if __name__ == "__main__":

    pergunta = input(
        "O que deseja pesquisar? "
    )

    resultados = pesquisar(
        pergunta
    )

    print(
        "\n=== RESULTADOS ==="
    )

    for i, link in enumerate(
        resultados,
        1,
    ):
        print(
            f"{i}. {link}"
        )
