"""
Avaliador da NEXUS.
Avalia a qualidade do estado atual e ajusta confiança.
"""

from cerebro.estado import EstadoPensamento


class AvaliadorNexus:

    def avaliar(self, estado: EstadoPensamento) -> EstadoPensamento:
        pontos = 0.0

        # Tem resposta?
        if estado.resposta and len(estado.resposta.strip()) > 20:
            pontos += 40
        elif estado.informacoes:
            pontos += 20

        # Tem fontes (quando era pesquisa)?
        if estado.intencao == "pesquisa":
            if estado.fontes:
                pontos += 25
            else:
                pontos -= 10

        # Quantidade de informações úteis
        infos_uteis = [
            i for i in estado.informacoes
            if not i.startswith("[pensamento]")
            and not i.startswith("[planejador]")
            and "Chamando módulo" not in i
        ]
        if len(infos_uteis) >= 1:
            pontos += 15
        if len(infos_uteis) >= 2:
            pontos += 10

        # Penalidade se resposta genérica demais
        if estado.resposta:
            genericas = [
                "não encontrei",
                "não foram encontradas",
                "processamento concluído",
                "não sei"
            ]
            if any(g in estado.resposta.lower() for g in genericas):
                pontos -= 15

        estado.confianca = max(0.0, min(100.0, estado.confianca + pontos))

        estado.adicionar_info(
            f"Avaliação final de confiança: {estado.confianca:.1f}%",
            origem="avaliador"
        )

        return estado
