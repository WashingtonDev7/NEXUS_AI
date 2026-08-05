class GeradorResposta:

    def gerar(self, estado):

        if estado.informacoes:

            informacoes_uteis = []

            for info in estado.informacoes:

                if (
                    "Chamando módulo" not in info
                    and "Links encontrados" not in info
                    and "Lendo primeira fonte" not in info
                    and "Gerando resumo" not in info
                    and "Executado:" not in info
                    and "Pensamento inicial" not in info
                ):
                    informacoes_uteis.append(info)

            if informacoes_uteis:
                resposta = "\n\n".join(informacoes_uteis)

            else:
                resposta = "Processamento concluído, mas não encontrei uma resposta útil."

        else:
            resposta = "Não encontrei informações suficientes."

        estado.resposta = resposta

        return estado