from abc import ABC, abstractmethod


class ProvedorIA(ABC):

    nome = "Provedor desconhecido"

    @abstractmethod
    def gerar(self, prompt):
        pass

    def disponivel(self):
        return True