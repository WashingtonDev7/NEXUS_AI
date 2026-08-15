"""
Buscador da NEXUS - usa DuckDuckGo HTML (sem API key).
"""

import urllib.parse
import requests
from bs4 import BeautifulSoup


def pesquisar(pergunta: str, max_results: int = 5) -> list:
    consulta = urllib.parse.quote(pergunta)
    url = f"https://html.duckduckgo.com/html/?q={consulta}"

    print(f"NEXUS pesquisando: {pergunta}")

    try:
        resposta = requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            },
            timeout=12
        )
        resposta.raise_for_status()

        sopa = BeautifulSoup(resposta.text, "html.parser")
        links = []

        for resultado in sopa.find_all("a", class_="result__a"):
            link = resultado.get("href")
            if not link:
                continue

            link = urllib.parse.unquote(link)

            # DuckDuckGo às vezes envolve o link
            if "uddg=" in link:
                link = link.split("uddg=")[1].split("&")[0]

            if link.startswith("http") and link not in links:
                links.append(link)

            if len(links) >= max_results:
                break

        return links

    except Exception as erro:
        print(f"Erro na busca: {erro}")
        return []


if __name__ == "__main__":
    q = input("O que deseja pesquisar? ")
    for l in pesquisar(q):
        print(l)
