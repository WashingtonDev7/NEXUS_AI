from __future__ import annotations

import json
import time
import uuid
from pathlib import Path

import requests


COMFY_URL = "http://127.0.0.1:8188"


class ComfyUIAPI:

    def __init__(self, base_url: str = COMFY_URL):
        self.base_url = base_url.rstrip("/")

    def status(self) -> bool:
        try:
            resposta = requests.get(
                f"{self.base_url}/system_stats",
                timeout=5,
            )

            return resposta.status_code == 200

        except requests.RequestException:
            return False

    def upload_imagem(
        self,
        arquivo: str | Path,
    ) -> dict:

        arquivo = Path(arquivo)

        if not arquivo.exists():
            raise FileNotFoundError(
                f"Imagem não encontrada: {arquivo}"
            )

        with arquivo.open("rb") as f:

            resposta = requests.post(
                f"{self.base_url}/upload/image",
                files={
                    "image": (
                        arquivo.name,
                        f,
                        "image/png",
                    )
                },
                data={
                    "type": "input",
                    "overwrite": "true",
                },
                timeout=120,
            )

        resposta.raise_for_status()

        return resposta.json()

    def enviar_workflow(
        self,
        workflow: dict,
        client_id: str | None = None,
    ) -> str:

        if client_id is None:
            client_id = str(uuid.uuid4())

        resposta = requests.post(
            f"{self.base_url}/prompt",
            json={
                "prompt": workflow,
                "client_id": client_id,
            },
            timeout=60,
        )

        resposta.raise_for_status()

        dados = resposta.json()

        if "prompt_id" not in dados:
            raise RuntimeError(
                f"ComfyUI não retornou prompt_id: {dados}"
            )

        return dados["prompt_id"]

    def aguardar_resultado(
        self,
        prompt_id: str,
        intervalo: float = 1.0,
        timeout: int = 600,
    ) -> dict:

        inicio = time.time()

        while True:

            if time.time() - inicio > timeout:
                raise TimeoutError(
                    "Tempo limite aguardando o ComfyUI."
                )

            resposta = requests.get(
                f"{self.base_url}/history/{prompt_id}",
                timeout=30,
            )

            resposta.raise_for_status()

            historico = resposta.json()

            if prompt_id in historico:
                return historico[prompt_id]

            time.sleep(intervalo)


if __name__ == "__main__":

    comfy = ComfyUIAPI()

    if comfy.status():
        print(
            "ComfyUI API: ONLINE"
        )
    else:
        print(
            "ComfyUI API: OFFLINE"
        )