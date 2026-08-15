"""
Analisador de fontes da NEXUS.
Recebe textos coletados da internet e gera uma resposta coerente via Ollama.
"""

from provedores.ollama import ProvedorOllama


class AnalisadorNexus:

    def __init__(self):
        self.provedor = ProvedorOllama()

    def analisar(self, pergunta: str, fontes: list) -> str:
        if not fontes:
            return "Não foram encontradas fontes para análise."

        # Limita o tamanho total para não estourar o contexto do modelo pequeno
        conteudos = []
        total_chars = 0
        limite = 6000  # ~1500-2000 tokens aproximadamente

        for fonte in fontes:
            if total_chars >= limite:
                break
            pedaco = fonte[:2000]
            conteudos.append(pedaco)
            total_chars += len(pedaco)

        texto_fontes = "\n\n---\n\n".join(conteudos)

        print(f"  → Fontes usadas: {len(conteudos)} | Caracteres: {total_chars}")

        prompt = f"""Você é o módulo de análise da NEXUS_AI.

Pergunta do usuário:
{pergunta}

Abaixo estão trechos de páginas da internet.
Analise apenas o que for relevante para a pergunta.
Ignore menus, anúncios, rodapés e conteúdo irrelevante.
Não invente informações que não estejam nas fontes.
Responda em português brasileiro de forma clara e direta.

FONTES:
{texto_fontes}

RESPOSTA:"""

        try:
            return self.provedor.gerar(prompt)
        except Exception as e:
            return f"Erro ao analisar fontes: {e}"
