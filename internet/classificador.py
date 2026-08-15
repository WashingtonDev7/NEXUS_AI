def classificar(pergunta: str) -> str:
    pergunta = pergunta.lower()

    if any(p in pergunta for p in [
        "python", "código", "programação", "linux", "github", "programar"
    ]):
        return "programacao"

    if any(p in pergunta for p in [
        "universo", "nasa", "planeta", "física", "ciência"
    ]):
        return "ciencia"

    if any(p in pergunta for p in ["notícia", "hoje", "aconteceu"]):
        return "noticias"

    if any(p in pergunta for p in [
        "tecnologia", "placa de vídeo", "processador", "software"
    ]):
        return "tecnologia"

    return "geral"
