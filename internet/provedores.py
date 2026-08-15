BUSCADORES = {
    "geral": ["DuckDuckGo", "Bing"],
    "programacao": ["Python.org", "GitHub", "Stack Overflow"],
    "ciencia": ["NASA", "ArXiv"],
    "tecnologia": ["GitHub"],
    "noticias": ["Portais de notícias"],
}


def listar_buscadores(categoria: str) -> list:
    return BUSCADORES.get(categoria, BUSCADORES["geral"])
