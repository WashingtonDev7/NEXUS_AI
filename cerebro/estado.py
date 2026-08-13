class EstadoPensamento:

    def __init__(self, pergunta):
        self.pergunta = pergunta

        # Percepção da entrada
        self.percepcao = None

        # Compreensão semântica
        self.compreensao = None

        # Objetivo definido pelo pensamento
        self.objetivo = None

        # Plano de execução
        self.plano = []

        # Informações coletadas/processadas
        self.informacoes = []

        # Resposta final
        self.resposta = None

        # Nível de confiança
        self.confianca = 0

    def mostrar(self):
        print("=== ESTADO DA NEXUS ===")
        print("Pergunta:", self.pergunta)
        print("Percepção:", self.percepcao)
        print("Compreensão:", self.compreensao)
        print("Objetivo:", self.objetivo)
        print("Plano:", self.plano)
        print("Informações:", self.informacoes)
        print("Confiança:", self.confianca)
        print("=======================")
