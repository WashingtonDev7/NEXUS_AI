BUSCADORES = {
    "geral": [
        "DuckDuckGo",
        "Bing"
    ],

    "programacao": [
        "Python.org",
        "GitHub",
        "Stack Overflow"
    ],

    "ciencia": [
        "NASA",
        "ArXiv"
    ],

    "tecnologia": [
        "Documentação oficial",
        "GitHub"
    ],

    "noticias": [
        "Portais de notícias"
    ]
}


def listar_buscadores(categoria):
    return BUSCADORES.get(categoria, BUSCADORES["geral"])