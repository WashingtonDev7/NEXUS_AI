from cerebro.estado import EstadoPensamento


def teste_estado():
    pensamento = EstadoPensamento(
        "Como funciona o NEXUS?"
    )

    pensamento.objetivo = "Entender a arquitetura da IA"
    pensamento.plano.append("Analisar módulos")
    pensamento.informacoes.append("Cérebro criado")

    pensamento.mostrar()


if __name__ == "__main__":
    teste_estado()