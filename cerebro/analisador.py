from provedores.ollama import ProvedorOllama


class AnalisadorNexus:

    def __init__(self):
        self.provedor = ProvedorOllama()

    def analisar(self, pergunta, fontes):

        if not fontes:
            return "Não foram encontradas fontes para análise."

        conteudo = "\n\n".join(fontes)

        print(f"Fontes recebidas: {len(fontes)}")
        print(f"Caracteres enviados ao Ollama: {len(conteudo)}")
        print(f"Palavras enviadas ao Ollama: {len(conteudo.split())}")

        prompt = f"""
Você é o módulo de análise da NEXUS_AI.

Pergunta do usuário:
{pergunta}

Analise as fontes abaixo.

Ignore menus, anúncios, rodapés e conteúdo irrelevante.

Identifique as informações relacionadas diretamente à pergunta.

Não invente informações.

FONTES:

{conteudo}

RESPOSTA:
"""

        return self.provedor.gerar(prompt)