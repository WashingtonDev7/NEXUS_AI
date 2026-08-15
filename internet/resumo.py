def resumir(texto: str, max_chars: int = 1500) -> str:
    if not texto:
        return ""
    texto = " ".join(texto.replace("\n", " ").split())
    if len(texto) <= max_chars:
        return texto
    return texto[:max_chars].rsplit(" ", 1)[0] + "..."
