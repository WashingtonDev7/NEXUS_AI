from __future__ import annotations

from laboratorio_evolucao.Agent_KB_adapter import AgentKBAdapter


class ExecutorNexus:

    def __init__(self):
        print("[NEXUS] Inicializando Agent-KB...")
        self.agent_kb = AgentKBAdapter()
        print("[NEXUS] Agent-KB ativo.")

    def executar(self, pergunta):
        """
        A NEXUS agora possui UM caminho de conhecimento/pesquisa:
        
            NEXUS -> Agent-KB

        Nada de infraestrutura antiga.
        """

        if pergunta is None:
            return ""

        pergunta = str(pergunta).strip()

        if not pergunta:
            return ""

        print("[NEXUS] Enviando tarefa para Agent-KB...")

        resultado = self.agent_kb.pesquisar(
            pergunta,
            quantidade=20
        )

        return resultado


    def processar(self, pergunta):
        return self.executar(pergunta)
