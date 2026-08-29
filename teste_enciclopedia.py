from conhecimento.leitor_enciclopedia import buscar_conhecimento_local

pergunta = "quero saber algo sobre stanford-dspy"

resultado = buscar_conhecimento_local(
    pergunta,
    limite_arquivos=3,
    limite_por_arquivo=2000
)

print("ENCICLOPÉDIA:", resultado["enciclopedia"])
print("ENCONTRADA:", resultado["encontrada"])
print("CARACTERES:", len(resultado["conteudo"]))

print("\n===== PRIMEIRO CONTEÚDO =====")
print(resultado["conteudo"][:5000])
