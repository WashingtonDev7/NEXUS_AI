from cerebro.cerebro import pensar
from memoria.memoria import guardar_informacao

print("NEXUS_AI iniciada!")
print("Digite 'sair' para encerrar.\n")

while True:
    mensagem = input("Você: ")

    if mensagem.lower() == "sair":
        print("NEXUS_AI: Até mais, Washington!")
        break

    resposta = pensar(mensagem)

    print("NEXUS_AI:", resposta)

    if "meu nome é" in mensagem.lower():
        nome = mensagem.split("é")[-1].strip()
        guardar_informacao("Qual meu nome?", nome)