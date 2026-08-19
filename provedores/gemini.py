import os
from google import genai
from provedores.base import ProvedorIA


class ProvedorGemini(ProvedorIA):
    nome = "Gemini"

    def __init__(self, modelo: str = "gemini-3.6-flash"):
        self.modelo = modelo
        self.chave = os.getenv("GEMINI_API_KEY")
        self.cliente = None

        if self.chave:
            self.cliente = genai.Client(api_key=self.chave)

    def disponivel(self) -> bool:
        return self.cliente is not None

    def gerar(self, prompt: str) -> str:
        if not self.cliente:
            return "Erro no Gemini: GEMINI_API_KEY não encontrada."

        try:
            resposta = self.cliente.models.generate_content(
                model=self.modelo,
                contents=prompt
            )

            return resposta.text or ""

        except Exception as e:
            return f"Erro no Gemini: {e}"
