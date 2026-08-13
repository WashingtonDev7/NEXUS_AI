def resumir(texto):

    if not texto:
        return ""

    texto = texto.replace("\n", " ")
    texto = " ".join(texto.split())

    limite = 4000

    if len(texto) > limite:
        texto = texto[:limite]

    return texto
