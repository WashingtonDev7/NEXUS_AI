import subprocess

from .base import ProvedorIA


class ProvedorOllama(ProvedorIA):

    nome = "Ollama"

    def __init__(self, modelo="llama3.2:3b"):
        self.modelo = modelo

    def disponivel(self):
        try:
            resultado = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True,
                timeout=5
            )

            return resultado.returncode == 0

        except Exception:
            return False

    def gerar(self, prompt):

        comando = [
            "ollama",
            "run",
            self.modelo
        ]

        resultado = subprocess.run(
            comando,
            input=prompt,
            capture_output=True,
            text=True
        )

        if resultado.returncode != 0:
            return f"Erro no Ollama: {resultado.stderr}"

        return resultado.stdout.strip()
