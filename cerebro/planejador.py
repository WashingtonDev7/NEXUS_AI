"""
Planejador da NEXUS.
Decide quais passos executar com base na intenção.
"""

from cerebro.estado import EstadoPensamento


class PlanejadorNexus:

    def criar_plano(
        self,
        estado: EstadoPensamento
    ) -> EstadoPensamento:

        intencao = estado.intencao or "conversa"

        planos = {

            "memoria_guardar": [
                "Extrair informação a ser guardada",
                "Salvar na memória",
                "Confirmar ao usuário"
            ],

            "memoria_buscar": [
                "Consultar memória",
                "Formar resposta a partir da memória"
            ],

            "pesquisa": [
                "Usar módulo de internet",
                "Coletar e analisar fontes",
                "Gerar resposta baseada nas fontes"
            ],

            "video": [
                "Analisar solicitação de vídeo",
                "Usar referência visual se necessário",
                "Enviar para o provedor de vídeo",
                "Aguardar processamento do vídeo",
                "Retornar vídeo gerado"
            ],

            "imagem": [
                "Analisar solicitação visual",
                "Usar referência visual se necessário",
                "Enviar diretamente ao provedor de imagem",
                "Retornar imagem gerada"
            ],

            "codigo": [
                "Analisar pedido de código",
                "Consultar conhecimento interno",
                "Gerar ou explicar código"
            ],

            "resumo": [
                "Identificar conteúdo a resumir",
                "Gerar resumo claro"
            ],

            "analise": [
                "Coletar informações relevantes",
                "Analisar em profundidade",
                "Explicar de forma estruturada"
            ],

            "conversa": [
                "Consultar memória se relevante",
                "Responder de forma natural"
            ],
        }

        estado.plano = planos.get(
            intencao,
            [
                "Analisar a pergunta",
                "Consultar conhecimento interno",
                "Gerar resposta"
            ]
        )

        estado.adicionar_info(
            f"Plano criado com {len(estado.plano)} etapas",
            origem="planejador"
        )

        return estado