from classificador import classificar
from provedores import listar_buscadores
from coletor import coletar
from buscador import pesquisar
from resumo import resumir


pergunta = input("Pergunta: ")

categoria = classificar(pergunta)

print("\nCategoria:")
print(categoria)

fontes = listar_buscadores(categoria)

print("\nFontes:")
print(fontes)

resultados = pesquisar(pergunta)

url = resultados[0]

print("\nAbrindo:")
print(url)

texto = coletar(url)

resposta = resumir(texto)

print("\nResumo do NEXUS:")
print(resposta)
