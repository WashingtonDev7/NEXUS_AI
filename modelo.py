class Modelo:
    def __init__(self):
        self.peso = random.random()
        self.bias = random.random()

    def treinar(self, dados):
        for dado in dados:
            self.peso += dado * 0.1
            self.bias += 0.1

    def prever(self, dado):
        return dado * self.peso + self.bias