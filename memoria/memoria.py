from .banco import (
    salvar,
    lembrar,
    salvar_conhecimento,
    buscar_conhecimento
)


def guardar_informacao(pergunta, resposta):
    salvar(pergunta, resposta)
    print("NEXUS_AI: Informação guardada na memória.")


def buscar_memoria(pergunta):
    return lembrar(pergunta)


def guardar_conhecimento(
    entidade,
    relacao,
    valor,
    contexto=None,
    origem=None
):
    salvar_conhecimento(
        entidade,
        relacao,
        valor,
        contexto,
        origem
    )

    print(
        f"NEXUS_AI: Conhecimento guardado: "
        f"{entidade} → {relacao} → {valor}"
    )


def buscar_conhecimento_semantico(entidade):
    return buscar_conhecimento(entidade)


print("Sistema de memória carregado!")
