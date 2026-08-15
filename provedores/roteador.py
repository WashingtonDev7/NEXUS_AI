from provedores.catalogo import CatalogoProvedores


class RoteadorIA:

    def __init__(self):
        self.catalogo = CatalogoProvedores()

    def classificar_tarefa(self, tarefa: str) -> str:
        texto = tarefa.lower()

        if any(p in texto for p in [
            "pesquisar", "pesquise", "notícia", "notícias",
            "hoje", "atualmente", "últimas notícias"
        ]):
            return "pesquisa"

        if any(p in texto for p in [
            "código", "programar", "python", "javascript",
            "programação", "erro no código"
        ]):
            return "programacao"

        if any(p in texto for p in ["resuma", "resumir", "resumo"]):
            return "resumo"

        if any(p in texto for p in [
            "analise", "analisar", "compare", "comparar", "explique"
        ]):
            return "analise"

        return "geral"

    def decidir_recurso(self, tarefa: str) -> str | None:
        tipo = self.classificar_tarefa(tarefa)

        if tipo == "pesquisa":
            return "internet"

        disponiveis = self.catalogo.disponiveis()
        if not disponiveis:
            return None

        for nome in disponiveis:
            if self.catalogo.capacidade(nome, tipo):
                return nome

        return disponiveis[0]

    def escolher(self, tarefa: str):
        recurso = self.decidir_recurso(tarefa)
        if recurso in (None, "internet"):
            return None
        return self.catalogo.obter(recurso)
