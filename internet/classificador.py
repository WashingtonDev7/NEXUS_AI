def classificar(pergunta):
    pergunta = pergunta.lower()

    if any(palavra in pergunta for palavra in [
        "python",
        "código",
        "programação",
        "linux",
        "github",
        "programar"
    ]):
        return "programacao"

    if any(palavra in pergunta for palavra in [
        "universo",
        "nasa",
        "planeta",
        "física",
        "ciência"
    ]):
        return "ciencia"

    if any(palavra in pergunta for palavra in [
        "notícia",
        "hoje",
        "aconteceu"
    ]):
        return "noticias"

    if any(palavra in pergunta for palavra in [
        "tecnologia",
        "placa de vídeo",
        "processador",
        "software"
    ]):
        return "tecnologia"

    return "geral"