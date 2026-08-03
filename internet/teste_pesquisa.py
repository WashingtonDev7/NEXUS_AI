from classificador import classificar
from provedores import listar_buscadores


pergunta = input("Pergunta: ")

categoria = classificar(pergunta)

print("\nCategoria:")
print(categoria)

print("\nFontes recomendadas:")
print(listar_buscadores(categoria))