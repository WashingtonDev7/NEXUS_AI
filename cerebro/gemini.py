import os
from google import genai


class ProvedorGemini:
    def __init__(self, modelo="gemini-3.6-flash"):
        chave = os.getenv("GEMINI_API_KEY")

        if not chave:
            raise RuntimeError("GEMINI_API_KEY não encontrada.")

        self.modelo = modelo
        self.cliente = genai.Client(api_key=chave)

    def gerar(self, pergunta: str) -> str:
        resposta = self.cliente.models.generate_content(
            model=self.modelo,
            contents=pergunta
        )

        return resposta.text or ""


if __name__ == "__main__":
    gemini = ProvedorGemini()
    resposta = gemini.gerar(
        "Responda apenas: Provedor Gemini da NEXUS_AI funcionando!"
    )
    print(resposta)
