"""
Gerador de Resposta final da NEXUS.
Limpa e organiza as informações para entregar ao usuário.
"""

from cerebro.estado import EstadoPensamento


class GeradorResposta:

    def gerar(self, estado: EstadoPensamento) -> EstadoPensamento:
        # Se já existe uma resposta boa, só limpa
        if estado.resposta and len(estado.resposta.strip()) > 30:
            estado.resposta = estado.resposta.strip()
            return estado

        # Filtra informações realmente úteis
        uteis = []
        for info in estado.informacoes:
            # Remove metadados internos
            if any(tag in info for tag in [
                "[pensamento]", "[planejador]", "[avaliador]",
                "Chamando módulo", "Plano criado", "Intenção detectada",
                "Objetivo:", "Avaliação final"
            ]):
                continue

            # Remove o prefixo [origem]
            if info.startswith("[") and "]" in info:
                info = info.split("]", 1)[-1].strip()

            if info and len(info) > 10:
                uteis.append(info)

        if uteis:
            # Pega a informação mais rica (geralmente a análise do Ollama)
            resposta = max(uteis, key=len)
            estado.resposta = resposta
        else:
            estado.resposta = (
                "Não consegui encontrar informações suficientes "
                "para responder com confiança. Pode reformular a pergunta?"
            )

        return estado
