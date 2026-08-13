from internet.buscador import pesquisar
from internet.coletor import coletar
from cerebro.analisador import AnalisadorNexus
from cerebro.resposta import RespostaNexus

try:
    from memoria.seletor_semantico import selecionar_conhecimento
except ImportError:
    selecionar_conhecimento = None


class ExecutorNexus:

    def executar(self, estado, provedor=None):

        memoria_encontrada = False

        for tarefa in estado.plano:

            tarefa_lower = tarefa.lower()

            # ==================================================
            # 1. MEMÓRIA SEMÂNTICA
            # ==================================================

            if "memória semântica" in tarefa_lower:

                print("\nConsultando memória semântica...")

                if selecionar_conhecimento is None:

                    print(
                        "Módulo de memória semântica indisponível."
                    )

                    estado.informacoes.append({
                        "tipo": "memoria_semantica",
                        "encontrado": False,
                        "resultados": []
                    })

                    continue

                try:

                    compreensao = (
                        estado.compreensao or {}
                    )

                    entidade = compreensao.get(
                        "entidade"
                    )

                    objeto = compreensao.get(
                        "objeto"
                    )

                    consulta = estado.pergunta

                    resultados_memoria = (
                        selecionar_conhecimento(
                            consulta,
                            entidade=entidade,
                            objeto=objeto,
                            atributos=compreensao.get(
                                "atributo"
                            ),
                            contexto=compreensao.get(
                                "tempo"
                            ),
                            limite=5
                        )
                    )

                    resultados_relevantes = []

                    for resultado in resultados_memoria:

                        if not resultado:
                            continue

                        resultado_entidade = ""
                        resultado_relacao = ""
                        resultado_valor = ""
                        resultado_contexto = ""

                        if isinstance(
                            resultado,
                            (tuple, list)
                        ):

                            if len(resultado) >= 4:

                                resultado_entidade = (
                                    str(resultado[0]).lower()
                                )

                                resultado_relacao = (
                                    str(resultado[1]).lower()
                                )

                                resultado_valor = (
                                    str(resultado[2]).lower()
                                )

                                resultado_contexto = (
                                    str(resultado[3]).lower()
                                )

                        entidade_bate = (
                            not entidade
                            or entidade.lower()
                            in resultado_entidade
                            or entidade.lower()
                            in resultado_valor
                            or entidade.lower()
                            in resultado_contexto
                        )

                        objeto_bate = (
                            not objeto
                            or objeto.lower()
                            in resultado_entidade
                            or objeto.lower()
                            in resultado_relacao
                            or objeto.lower()
                            in resultado_valor
                            or objeto.lower()
                            in resultado_contexto
                        )

                        if entidade_bate and objeto_bate:

                            resultados_relevantes.append(
                                resultado
                            )

                    if resultados_relevantes:

                        memoria_encontrada = True

                        print(
                            "Conhecimentos relevantes encontrados: "
                            f"{len(resultados_relevantes)}"
                        )

                        estado.informacoes.append({
                            "tipo": "memoria_semantica",
                            "encontrado": True,
                            "entidade": entidade,
                            "objeto": objeto,
                            "resultados":
                                resultados_relevantes
                        })

                    else:

                        print(
                            "Nenhum conhecimento relevante "
                            "encontrado na memória."
                        )

                        estado.informacoes.append({
                            "tipo": "memoria_semantica",
                            "encontrado": False,
                            "entidade": entidade,
                            "objeto": objeto,
                            "resultados": []
                        })

                except Exception as erro:

                    print(
                        f"Erro ao consultar memória: {erro}"
                    )

                    estado.informacoes.append({
                        "tipo": "memoria_semantica",
                        "encontrado": False,
                        "resultados": [],
                        "erro": str(erro)
                    })

            # ==================================================
            # 2. INTERNET
            # ==================================================

            elif "internet" in tarefa_lower:

                if memoria_encontrada:

                    print(
                        "\nMemória semântica suficiente."
                    )

                    print(
                        "Pesquisa na internet ignorada."
                    )

                    continue

                print(
                    "\nMemória insuficiente."
                )

                print(
                    f"NEXUS pesquisando: "
                    f"{estado.pergunta}"
                )

                estado.informacoes.append({
                    "tipo": "internet",
                    "status": "pesquisa_iniciada"
                })

                resultados = pesquisar(
                    estado.pergunta
                )

                fontes = []

                total_resultados = len(
                    resultados
                )

                for indice, link in enumerate(
                    resultados,
                    start=1
                ):

                    print(
                        f"Lendo fonte "
                        f"{indice}/{total_resultados}..."
                    )

                    conteudo = coletar(
                        link
                    )

                    if conteudo:

                        fontes.append(
                            conteudo
                        )

                print(
                    f"Fontes válidas: "
                    f"{len(fontes)}"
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

                    estado.informacoes.append({
                        "tipo": "internet",
                        "status": "sem_fontes",
                        "mensagem":
                            "Nenhuma fonte válida foi encontrada."
                    })

            # ==================================================
            # 3. CONHECIMENTO INTERNO
            # ==================================================

            elif "conhecimento interno" in tarefa_lower:

                if provedor is not None:

                    print(
                        f"Consultando provedor: "
                        f"{provedor.nome}"
                    )

                    prompt = f"""
Você é a NEXUS_AI.

Pergunta do usuário:
{estado.pergunta}

Percepção:
{estado.percepcao}

Compreensão:
{estado.compreensao}

Objetivo:
{estado.objetivo}

Informações disponíveis:
{estado.informacoes}

Responda de forma clara, útil e objetiva.
"""

                    resposta = provedor.gerar(
                        prompt
                    )

                    estado.informacoes.append({
                        "tipo": "conhecimento_interno",
                        "resposta": resposta
                    })

                else:

                    estado.informacoes.append({
                        "tipo": "erro",
                        "mensagem":
                            "Nenhum provedor de IA disponível."
                    })

            # ==================================================
            # 4. OUTRAS TAREFAS
            # ==================================================

            else:

                estado.informacoes.append({
                    "tipo": "execucao",
                    "tarefa": tarefa
                })

        # ==================================================
        # 5. GERAR RESPOSTA FINAL
        # ==================================================

        try:

            resposta_final = RespostaNexus().gerar(
                estado
            )

            estado.informacoes.append({
                "tipo": "resposta_final",
                "resposta": resposta_final
            })

            estado.resposta = resposta_final

        except Exception as erro:

            print(
                f"Erro ao gerar resposta final: {erro}"
            )

            estado.informacoes.append({
                "tipo": "erro",
                "mensagem":
                    f"Erro ao gerar resposta final: {erro}"
            })

        estado.confianca += 10

        return estado

