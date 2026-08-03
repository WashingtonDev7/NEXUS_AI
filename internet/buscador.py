import urllib.parse
import requests
from bs4 import BeautifulSoup


def pesquisar(pergunta):
    consulta = urllib.parse.quote(pergunta)

    url = f"https://html.duckduckgo.com/html/?q={consulta}"

    print(f"NEXUS pesquisando: {pergunta}")
    print(f"Busca: {url}")

    try:
        resposta = requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0"
            },
            timeout=10
        )

        sopa = BeautifulSoup(
            resposta.text,
            "html.parser"
        )

        links = []

        resultados = sopa.find_all(
            "a",
            class_="result__a"
        )

        for resultado in resultados:
            link = resultado.get("href")

            if link:
                link = urllib.parse.unquote(link)

                if "uddg=" in link:
                    link = link.split("uddg=")[1]
                    link = link.split("&")[0]

                links.append(link)

        return links[:5]

    except Exception as erro:
        print("Erro:", erro)
        return []


if __name__ == "__main__":
    pergunta = input("O que deseja pesquisar? ")

    resultados = pesquisar(pergunta)

    print("\nResultados encontrados:")

    for link in resultados:
        print(link)