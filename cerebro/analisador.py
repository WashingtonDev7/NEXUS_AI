"""
Analisador de fontes da NEXUS.
Usa o RoteadorIA para escolher o melhor provedor.
Gemini é usado como principal quando disponível.
Ollama funciona como fallback local.
"""

from provedores.ollama import ProvedorOllama
from provedores.roteador import RoteadorIA


class AnalisadorNexus:

    def __init__(self):
        self.roteador = RoteadorIA()
        self.fallback = ProvedorOllama()

    def analisar(self, pergunta: str, fontes: list) -> str:
        if not fontes:
            return "Não foram encontradas fontes para análise."

        # Limita o tamanho total para evitar contexto excessivo.
        conteudos = []
        total_chars = 0
        limite = 6000

        for fonte in fontes:
            if total_chars >= limite:
                break

            pedaco = fonte[:2000]
            conteudos.append(pedaco)
            total_chars += len(pedaco)

        texto_fontes = "\n\n---\n\n".join(conteudos)

        print(
            f"  → Fontes usadas: {len(conteudos)} | "
            f"Caracteres: {total_chars}"
        )

        prompt = f"""Você é o módulo de análise da NEXUS_AI.

Pergunta do usuário:
{pergunta}

Abaixo estão trechos de páginas da internet.

Analise as fontes para responder à pergunta.

Regras:
- Use somente informações relevantes encontradas nas fontes.
- Não invente informações.
- Se houver informações conflitantes, informe a divergência.
- Responda em português brasileiro.
- Seja claro, direto e objetivo.
- Não mencione menus, anúncios ou conteúdo irrelevante.

FONTES:
{texto_fontes}

RESPOSTA:"""

        # ---------------------------------------------------------
        # Escolha automática do provedor
        # ---------------------------------------------------------

        provedor = self.roteador.escolher(pergunta)

        if provedor:
            print(f"  → Analisando fontes com {provedor.nome}...")

            try:
                resposta = provedor.gerar(prompt)

                if resposta and not resposta.startswith("Erro no "):
                    return resposta

                print(
                    f"  → {provedor.nome} não conseguiu responder."
                )
                print("  → Ativando fallback: Ollama...")

            except Exception as erro:
                print(
                    f"  → Erro no {provedor.nome}: {erro}"
                )
                print("  → Ativando fallback: Ollama...")

        # ---------------------------------------------------------
        # Fallback local
        # ---------------------------------------------------------

        if self.fallback.disponivel():
            print("  → Analisando fontes com Ollama...")

            try:
                resposta = self.fallback.gerar(prompt)

                if resposta and "Erro no Ollama" not in resposta:
                    return resposta

                return resposta

            except Exception as erro:
                return f"Erro ao analisar fontes com Ollama: {erro}"

        return "Nenhum provedor de IA está disponível para analisar as fontes."
