class AvaliadorNexus:

    def avaliar(self, estado):

        print("\n=== AVALIAÇÃO DA NEXUS ===")

        confianca = 0
        informacoes_validas = 0

        memoria_encontrada = False
        internet_encontrada = False
        erros = 0

        compreensao = estado.compreensao or {}

        entidade = compreensao.get(
            "entidade"
        )

        objeto = compreensao.get(
            "objeto"
        )

        # ==================================================
        # ANALISAR TODAS AS INFORMAÇÕES
        # ==================================================

        for informacao in estado.informacoes:

            if not informacao:
                continue

            # --------------------------------------------------
            # Dicionários estruturados
            # --------------------------------------------------

            if isinstance(informacao, dict):

                tipo = informacao.get(
                    "tipo"
                )

                # ==================================================
                # MEMÓRIA SEMÂNTICA
                # ==================================================

                if tipo == "memoria_semantica":

                    resultados = informacao.get(
                        "resultados",
                        []
                    )

                    encontrado = informacao.get(
                        "encontrado",
                        False
                    )

                    if encontrado and resultados:

                        memoria_encontrada = True

                        informacoes_validas += len(
                            resultados
                        )

                        # A memória semântica é uma evidência
                        # forte porque foi encontrada internamente.
                        confianca += 40

                        print(
                            f"Memória semântica: "
                            f"{len(resultados)} conhecimento(s)"
                        )

                        # ------------------------------------------
                        # Analisar qualidade dos resultados
                        # ------------------------------------------

                        for resultado in resultados:

                            similaridade = None

                            # --------------------------------------
                            # Resultado em dicionário
                            # --------------------------------------

                            if isinstance(
                                resultado,
                                dict
                            ):

                                valor_similaridade = (
                                    resultado.get(
                                        "similaridade"
                                    )
                                )

                                if valor_similaridade is not None:

                                    try:

                                        similaridade = float(
                                            valor_similaridade
                                        )

                                    except (
                                        TypeError,
                                        ValueError
                                    ):

                                        similaridade = None

                            # --------------------------------------
                            # Resultado em tupla/lista
                            # --------------------------------------

                            elif isinstance(
                                resultado,
                                (tuple, list)
                            ):

                                # O seletor atual retorna
                                # conhecimento com 5 campos.
                                #
                                # Futuras versões podem acrescentar
                                # o score como último campo.
                                if len(resultado) >= 6:

                                    ultimo = resultado[-1]

                                    if isinstance(
                                        ultimo,
                                        (int, float)
                                    ):

                                        similaridade = float(
                                            ultimo
                                        )

                            # --------------------------------------
                            # Aplicar bônus somente quando
                            # houver similaridade disponível
                            # --------------------------------------

                            if similaridade is not None:

                                similaridade = max(
                                    0.0,
                                    min(
                                        1.0,
                                        similaridade
                                    )
                                )

                                print(
                                    "Similaridade semântica: "
                                    f"{similaridade:.4f}"
                                )

                                if similaridade >= 0.90:

                                    confianca += 25

                                elif similaridade >= 0.80:

                                    confianca += 20

                                elif similaridade >= 0.70:

                                    confianca += 15

                                elif similaridade >= 0.60:

                                    confianca += 10

                                elif similaridade >= 0.50:

                                    confianca += 5

                            else:

                                print(
                                    "Similaridade semântica: "
                                    "não disponível no resultado atual."
                                )

                # ==================================================
                # INTERNET
                # ==================================================

                elif tipo == "internet":

                    internet_encontrada = True

                    if informacao.get(
                        "status"
                    ) == "pesquisa_iniciada":

                        confianca += 5

                        print(
                            "Internet: pesquisa iniciada."
                        )

                # ==================================================
                # ERRO
                # ==================================================

                elif tipo == "erro":

                    erros += 1

                    print(
                        "NEXUS_AI: erro encontrado "
                        "durante o processamento."
                    )

                # ==================================================
                # CONHECIMENTO INTERNO
                # ==================================================

                elif tipo == "conhecimento_interno":

                    resposta = informacao.get(
                        "resposta"
                    )

                    if resposta:

                        informacoes_validas += 1

                        confianca += 20

                        print(
                            "Conhecimento interno encontrado."
                        )

                # ==================================================
                # ANÁLISE ESTRUTURADA DO OLLAMA
                # ==================================================

                elif "candidatos" in informacao:

                    candidatos = informacao.get(
                        "candidatos",
                        []
                    )

                    evidencias = informacao.get(
                        "evidencias",
                        []
                    )

                    if candidatos:

                        informacoes_validas += len(
                            candidatos
                        )

                        confianca += 20

                        print(
                            f"Candidatos encontrados: "
                            f"{len(candidatos)}"
                        )

                    if evidencias:

                        informacoes_validas += len(
                            evidencias
                        )

                        confianca += 10

                        print(
                            f"Evidências encontradas: "
                            f"{len(evidencias)}"
                        )

            # --------------------------------------------------
            # Texto simples
            # --------------------------------------------------

            elif isinstance(
                informacao,
                str
            ):

                if informacao.strip():

                    informacoes_validas += 1

                    confianca += 5

        # ==================================================
        # AJUSTES DE CONFIANÇA
        # ==================================================

        if memoria_encontrada:

            ambiguidades = compreensao.get(
                "ambiguidades",
                []
            )

            if not ambiguidades:

                confianca += 20

                print(
                    "Memória encontrada sem ambiguidades."
                )

            else:

                print(
                    f"Ambiguidades encontradas: "
                    f"{len(ambiguidades)}"
                )

                confianca -= (
                    len(ambiguidades) * 5
                )

        # ==================================================
        # INTERNET COMO EVIDÊNCIA COMPLEMENTAR
        # ==================================================

        if internet_encontrada:

            print(
                "Internet utilizada como "
                "evidência complementar."
            )

        # ==================================================
        # PENALIZAR ERROS
        # ==================================================

        if erros:

            confianca -= erros * 10

        # ==================================================
        # LIMITAR CONFIANÇA
        # ==================================================

        confianca = max(
            0,
            min(
                100,
                confianca
            )
        )

        estado.confianca = confianca

        # ==================================================
        # CLASSIFICAÇÃO DA QUALIDADE
        # ==================================================

        if confianca >= 80:

            qualidade = "ALTA"

        elif confianca >= 50:

            qualidade = "BOA"

        elif confianca >= 25:

            qualidade = "MODERADA"

        else:

            qualidade = "INSUFICIENTE"

        # ==================================================
        # RESULTADO
        # ==================================================

        print(
            f"Informações válidas: "
            f"{informacoes_validas}"
        )

        print(
            f"Confiança: {confianca}%"
        )

        print(
            f"Qualidade: {qualidade}"
        )

        print(
            "=== FIM DA AVALIAÇÃO ===\n"
        )

        return estado
