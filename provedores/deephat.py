import json
import requests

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
                timeout=3
            )
            return resposta.status_code == 200
        except Exception:
            return False

    def gerar(self, prompt: str) -> str:
        return self.gerar_resposta(prompt)

    def gerar_resposta(self, prompt, historico=None):
        mensagens = [
            {
                "role": "system",
                "content": (
                    "You are DeepHat. "
                    "Follow the user's instructions exactly. "
                    "Answer the user's request directly."
                )
            }
        ]

        if historico:
            mensagens.extend(historico)

        mensagens.append({
            "role": "user",
            "content": prompt
        })

        payload = {
            "model": r"F:\NEXUS\models\DeepHat\DeepHat-V1-7B.Q4_K_M.gguf",
            "messages": mensagens,
            "temperature": 0,
            "max_tokens": 30,
            "stream": False
        }

        try:
            corpo = json.dumps(
                payload,
                ensure_ascii=False
            ).encode("utf-8")

            resposta = requests.post(
                self.endpoint,
                data=corpo,
                headers={
                    "Content-Type": "application/json; charset=utf-8"
                },
                timeout=120
            )

            print("DEBUG HTTP:", resposta.status_code)
            print("DEBUG RAW:", repr(resposta.text))

            resposta.raise_for_status()

            dados = resposta.json()

            print(
                "DEBUG JSON:",
                json.dumps(
                    dados,
                    ensure_ascii=False,
                    indent=2
                )
            )

            escolhas = dados.get("choices", [])

            if not escolhas:
                return "Erro: DeepHat não retornou choices."

            mensagem = escolhas[0].get("message", {})

            conteudo = mensagem.get("content")

            print("DEBUG CONTENT:", repr(conteudo))

            if conteudo is None:
                return "Erro: DeepHat retornou content nulo."

            return str(conteudo).strip()

        except requests.exceptions.ConnectionError:
            return "Servidor DeepHat não está rodando na porta 8080."

        except requests.exceptions.Timeout:
            return "Tempo esgotado. O modelo pode estar muito ocupado."

        except Exception as erro:
            return f"Erro no DeepHat: {erro}"


if __name__ == "__main__":
    provedor = ProvedorDeepHat()

    print("=== TESTE DO PROVEDOR DEEPHAT ===")
    print("Disponível:", provedor.disponivel())

    if provedor.disponivel():
        resposta = provedor.gerar(
            "Reply only with: NEXUS CONNECTED TO DEEPHAT"
        )

        print("\n=== RESPOSTA FINAL ===")
        print(repr(resposta))
        print(resposta)
    else:
        print("DeepHat não está disponível.")

