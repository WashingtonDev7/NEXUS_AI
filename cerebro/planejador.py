class PlanejadorNexus:

    def criar_plano(self, estado):

        pergunta = estado.pergunta.lower()

        plano = []

        compreensao = estado.compreensao or {}

        entidade = compreensao.get(
            "entidade"
        )

        objeto = compreensao.get(
            "objeto"
        )

        ambiguidades = compreensao.get(
            "ambiguidades",
            []
        )

        # Mostra o raciocínio do planejamento
        print("\n=== PLANO DA NEXUS ===")

        if entidade:
            plano.append(
                f"Identificar entidade: {entidade}"
            )

        if objeto:
            plano.append(
                f"Identificar objeto: {objeto}"
            )

        # Primeiro tentar conhecimento interno
        plano.append(
            "Consultar memória semântica"
        )

        # Se houver ambiguidades, registrar para avaliação
        if ambiguidades:

            plano.append(
                "Avaliar ambiguidades da pergunta"
            )

        # Perguntas temporais ou de pesquisa
        palavras_atualidade = [
            "hoje",
            "atualmente",
            "agora",
            "último",
            "última",
            "recentemente",
            "notícia",
            "notícias"
        ]

        precisa_atualidade = any(
            termo in pergunta
            for termo in palavras_atualidade
        )

        palavras_pesquisa = [
            "pesquisar",
            "pesquise",
            "pesquisa",
            "procure",
            "buscar",
            "busque",
            "quem é",
            "o que é",
            "como funciona"
        ]

        pediu_pesquisa = any(
            termo in pergunta
            for termo in palavras_pesquisa
        )

        # Internet só entra quando necessário
        if precisa_atualidade or pediu_pesquisa:

            plano.append(
                "Usar módulo de internet se a memória não for suficiente"
            )

        else:

            plano.append(
                "Usar módulo de internet somente se a memória não responder"
            )

        plano.append(
            "Avaliar qualidade das informações encontradas"
        )

        plano.append(
            "Gerar resposta baseada no contexto"
        )

        estado.plano = plano

        for indice, tarefa in enumerate(
            estado.plano,
            start=1
        ):

            print(
                f"{indice}. {tarefa}"
            )

        print(
            "=== FIM DO PLANO ===\n"
        )

        return estado
