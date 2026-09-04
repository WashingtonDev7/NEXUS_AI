from cerebro.pensamento import PensamentoNexus
from cerebro.decisor import DecisorNexus
from laboratorio_evolucao.Agent_KB_adapter import AgentKBAdapter


class CicloNexus:

    def __init__(self):
        print("[NEXUS] Inicializando ciclo...")
        self.agent_kb = AgentKBAdapter()
        self.decisor = DecisorNexus()
        print("[NEXUS] Ciclo ativo.")
        print("[NEXUS] Agent-KB ativo.")

    def processar(self, pergunta: str) -> str:

        print("\n=== CICLO DA NEXUS ===")
        print(f"Pergunta: {pergunta}")

        # 1. Pensamento
        try:
            pensamento = PensamentoNexus(pergunta)
            estado = pensamento.analisar()

            print(f"Intenção : {getattr(estado, 'intencao', 'pesquisa')}")
            print(f"Objetivo : {getattr(estado, 'objetivo', pergunta)}")
        except Exception as e:
            print(f"[NEXUS] Pensamento indisponível: {e}")
            estado = None

        # 2. Decisão
        try:
            if estado is not None:
                decisao = self.decisor.decidir(estado)
                print(f"Decisão  : {getattr(decisao, 'origem', 'internet')}")
                print(f"Motivo   : {getattr(decisao, 'motivo', 'Agent-KB')}")
        except Exception as e:
            print(f"[NEXUS] Decisor indisponível: {e}")

        # 3. Agent-KB
        print("[NEXUS] Enviando pergunta para Agent-KB...")

        resultados = self.agent_kb.pesquisar(
            pergunta,
            quantidade=20
        )

        print(f"[NEXUS] Agent-KB retornou {len(resultados)} resultados.")

        if not resultados:
            return "Não encontrei resultados para essa pesquisa."

        # 4. Monta resposta
        resposta = []
        resposta.append(
            f"Encontrei {len(resultados)} resultados através do Agent-KB:\n"
        )

        for i, item in enumerate(resultados, 1):

            if isinstance(item, dict):
                titulo = item.get("title", "Sem título")
                snippet = item.get("snippet", "")
                link = item.get("link", "")

                resposta.append(f"{i}. {titulo}")

                if snippet:
                    resposta.append(f"   {snippet}")

                if link:
                    resposta.append(f"   {link}")

                resposta.append("")

            else:
                resposta.append(f"{i}. {item}\n")

        print("======================\n")

        return "\n".join(resposta)
