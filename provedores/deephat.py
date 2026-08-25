import requests
import json

from provedores.base import ProvedorIA


class ProvedorDeepHat(ProvedorIA):
    nome = "DeepHat"

    def __init__(self, host="127.0.0.1", port=8080):
        self.host = host
        self.port = port
        self.url = f"http://{host}:{port}"
        self.endpoint = f"{self.url}/v1/chat/completions"

    def disponivel(self) -> bool:
        try:
            resposta = requests.get(
                f"{self.url}/health",
                timeout=2
            )
            return resposta.status_code == 200
        except Exception:
            return False

    def gerar(self, prompt: str) -> str:
        return self.gerar_resposta(prompt)

    def gerar_resposta(self, prompt, historico=None):
        mensagens = []

        if historico:
            mensagens.extend(historico)

        mensagens.append({
            "role": "user",
            "content": prompt
        })

        payload = {
            "messages": mensagens,
            "temperature": 0.7,
            "max_tokens": 2048,
            "stream": False
        }

        try:
            resposta = requests.post(
                self.endpoint,
                json=payload,
                timeout=120
            )

            resposta.raise_for_status()

            dados = resposta.json()

            return dados["choices"][0]["message"]["content"].strip()

        except requests.exceptions.ConnectionError:
            return "❌ Servidor DeepHat não está rodando na porta 8080."

        except requests.exceptions.Timeout:
            return "❌ Tempo esgotado. O modelo pode estar muito ocupado."

        except Exception as erro:
            return f"❌ Erro no DeepHat: {erro}"


if __name__ == "__main__":
    provedor = ProvedorDeepHat()

    print("Disponível:", provedor.disponivel())

    if provedor.disponivel():
        print(
            provedor.gerar(
                "Responda somente: NEXUS CONECTADA AO DEEPHAT"
            )
        )
    else:
        print("DeepHat não está disponível.")
