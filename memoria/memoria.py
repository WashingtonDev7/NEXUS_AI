from .banco import salvar, lembrar


def guardar_informacao(pergunta, resposta):
    salvar(pergunta, resposta)
    print("NEXUS_AI: Informação guardada na memória.")


def buscar_memoria(pergunta):
    resultado = lembrar(pergunta)
    return resultado


print("Sistema de memória carregado!")