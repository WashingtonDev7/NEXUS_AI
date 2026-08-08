from internet.buscador import pesquisar
from internet.coletor import coletar
from internet.resumo import resumir
from cerebro.analisador import AnalisadorNexus


class ExecutorNexus:

    def executar(self, estado):

        for tarefa in estado.plano:

            if "internet" in tarefa.lower():

                estado.informacoes.append(
                    "Chamando módulo de internet..."
                )

                resultados = pesquisar(
                    estado.pergunta
                )

                fontes = []

                total_resultados = len(resultados)

                for indice, link in enumerate(
                    resultados,
                    start=1
                ):

                    print(
                        f"Lendo fonte {indice}/{total_resultados}..."
                    )

                    conteudo = coletar(link)

                    if conteudo:
                        fontes.append(conteudo)

                print(
                    f"Fontes válidas: {len(fontes)}"
                )

                if fontes:

                    analisador = AnalisadorNexus()

                    print(
                        "Analisando fontes com Ollama..."
                    )

                    analise = analisador.analisar(
                        estado.pergunta,
                        fontes
                    )

                    estado.informacoes.append(
                        analise
                    )

                else:

                    estado.informacoes.append(
                        "Nenhuma fonte válida foi encontrada."
                    )

            else:

                estado.informacoes.append(
                    f"Executado: {tarefa}"
                )

        estado.confianca += 10

        return estado