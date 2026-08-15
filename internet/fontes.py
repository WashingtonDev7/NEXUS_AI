FONTES = {
    "Python.org": "https://www.python.org",
    "GitHub": "https://github.com",
    "Stack Overflow": "https://stackoverflow.com",
    "NASA": "https://www.nasa.gov",
    "ArXiv": "https://arxiv.org",
    "DuckDuckGo": "https://duckduckgo.com",
    "Bing": "https://www.bing.com",
}


def pegar_link(fonte: str) -> str | None:
    return FONTES.get(fonte)


def escolher_fonte(pergunta: str, lista_fontes: list) -> str:
    pergunta = pergunta.lower()

    if "python" in pergunta:
        return "Python.org"
    if "código" in pergunta or "programar" in pergunta:
        return "GitHub"
    if "nasa" in pergunta or "universo" in pergunta:
        return "NASA"

    return lista_fontes[0] if lista_fontes else "DuckDuckGo"
