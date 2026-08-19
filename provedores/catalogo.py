from provedores.ollama import ProvedorOllama
from provedores.gemini import ProvedorGemini


class CatalogoProvedores:

    def __init__(self):
        self.provedores = {
            "gemini": ProvedorGemini(),
            "ollama": ProvedorOllama()
        }

        self.capacidades = {
            "gemini": {
                "local": False,
                "gratuito": True,
                "pesquisa": False,
                "programacao": True,
                "resumo": True,
                "analise": True,
                "geral": True
            },

            "ollama": {
                "local": True,
                "gratuito": True,
                "pesquisa": False,
                "programacao": True,
                "resumo": True,
                "analise": True,
                "geral": True
            }
        }

    def listar(self):
        return list(self.provedores.keys())

    def obter(self, nome: str):
        return self.provedores.get(nome)

    def disponiveis(self):
        return [
            nome for nome, p in self.provedores.items()
            if p.disponivel()
        ]

    def capacidade(self, nome: str, tarefa: str) -> bool:
        return self.capacidades.get(nome, {}).get(tarefa, False)
