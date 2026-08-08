from .ollama import ProvedorOllama


class CatalogoProvedores:

    def __init__(self):

        self.provedores = {
            "ollama": ProvedorOllama()
        }

        self.capacidades = {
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

    def obter(self, nome):

        return self.provedores.get(nome)

    def disponiveis(self):

        resultado = []

        for nome, provedor in self.provedores.items():

            if provedor.disponivel():
                resultado.append(nome)

        return resultado

    def capacidade(self, nome, tarefa):

        dados = self.capacidades.get(nome, {})

        return dados.get(tarefa, False)