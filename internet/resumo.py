def resumir(texto):

    if not texto:
        return ""

    texto = texto.replace("\n", " ")
    texto = " ".join(texto.split())

    return texto

