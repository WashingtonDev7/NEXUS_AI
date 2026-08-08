from .catalogo import CatalogoProvedores


class RoteadorIA:

    def __init__(self):
        self.catalogo = CatalogoProvedores()

    def classificar_tarefa(self, tarefa):

        texto = tarefa.lower()

        if any(palavra in texto for palavra in [
            "pesquisar",
            "pesquise",
            "notícia",
            "notícias",
            "hoje",
            "atualmente",
            "últimas notícias"
        ]):
            return "pesquisa"

        if any(palavra in texto for palavra in [
            "código",
            "programar",
            "python",
            "javascript",
            "programação",
            "erro no código"
        ]):
            return "programacao"

        if any(palavra in texto for palavra in [
            "resuma",
            "resumir",
            "resumo",
            "resumir texto"
        ]):
            return "resumo"

        if any(palavra in texto for palavra in [
            "analise",
            "analisar",
            "compare",
            "comparar",
            "explique",
            "explica"
        ]):
            return "analise"

        return "geral"

    def decidir_recurso(self, tarefa):

        tipo = self.classificar_tarefa(tarefa)

        # Pesquisa na web é responsabilidade
        # do módulo de Internet.
        if tipo == "pesquisa":
            return "internet"

        disponiveis = self.catalogo.disponiveis()

        if not disponiveis:
            return None

        for nome in disponiveis:

            if self.catalogo.capacidade(nome, tipo):
                return nome

        return disponiveis[0]

    def escolher(self, tarefa):

        recurso = self.decidir_recurso(tarefa)

        if recurso in (None, "internet"):
            return None

        return self.catalogo.obter(recurso)

