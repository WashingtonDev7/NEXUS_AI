def resumir(texto):
    texto = texto.replace("\n", " ")

    palavras = texto.split()

    resumo = " ".join(palavras[:150])

    return resumo