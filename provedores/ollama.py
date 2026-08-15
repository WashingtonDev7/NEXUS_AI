import subprocess
from provedores.base import ProvedorIA


class ProvedorOllama(ProvedorIA):
    nome = "Ollama"

    def __init__(self, modelo: str = "llama3.2:3b"):
        self.modelo = modelo

    def disponivel(self) -> bool:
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

    def gerar(self, prompt: str) -> str:
        comando = [
            "ollama", "run", self.modelo, prompt
        ]

        try:
            resultado = subprocess.run(
                comando,
                capture_output=True,
                text=True,
                timeout=120
            )

            if resultado.returncode != 0:
                return f"Erro no Ollama: {resultado.stderr.strip()}"

            return resultado.stdout.strip()

        except subprocess.TimeoutExpired:
            return "Erro no Ollama: tempo esgotado (timeout)."
        except Exception as e:
            return f"Erro no Ollama: {e}"
