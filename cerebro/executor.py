from internet.buscador import pesquisar
from internet.coletor import coletar
from internet.resumo import resumir


class ExecutorNexus:

    def executar(self, estado):

        for tarefa in estado.plano:

            if "internet" in tarefa.lower():

                estado.informacoes.append(
                    "Chamando módulo de internet..."
                )

                resultados = pesquisar(estado.pergunta)

                estado.informacoes.append(
                    f"Links encontrados: {resultados}"
                )

                if resultados:

                    primeira_fonte = resultados[0]

                    estado.informacoes.append(
                        "Lendo primeira fonte..."
                    )

                    conteudo = coletar(primeira_fonte)

                    estado.informacoes.append(
                        "Gerando resumo..."
                    )

                    resumo_final = resumir(conteudo)

                    estado.informacoes.append(
                        resumo_final
                    )

            else:
                estado.informacoes.append(
                    f"Executado: {tarefa}"
                )

        estado.confianca += 10

        return estado