import requests
from bs4 import BeautifulSoup


def coletar(url):
    try:
        resposta = requests.get(
            url,
            timeout=10,
            headers={
                "User-Agent": "NEXUS_AI/1.0"
            }
        )

        resposta.raise_for_status()

        pagina = BeautifulSoup(
            resposta.text,
            "html.parser"
        )

        texto = pagina.get_text(
            separator=" ",
            strip=True
        )

        return texto[:3000]

    except Exception as erro:
        return f"Erro ao coletar página: {erro}"
    