from abc import ABC, abstractmethod


class ProvedorIA(ABC):
    nome = "Provedor desconhecido"

    @abstractmethod
    def gerar(self, prompt: str) -> str:
        pass

    def disponivel(self) -> bool:
        return True
