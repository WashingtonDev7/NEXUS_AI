class EstadoPensamento:
    def __init__(self, pergunta):
        self.pergunta = pergunta
        self.objetivo = None
        self.plano = []
        self.informacoes = []
        self.resposta = None
        self.confianca = 0

    def mostrar(self):
        print("=== ESTADO DO NEXUS ===")
        print("Pergunta:", self.pergunta)
        print("Objetivo:", self.objetivo)
        print("Plano:", self.plano)
        print("Informações:", self.informacoes)
        print("Confiança:", self.confianca)
        print("=======================")