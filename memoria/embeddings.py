import json
import subprocess

MODELO = "nomic-embed-text"

def gerar_embedding(texto):
    resultado = subprocess.run(
        [
            "curl",
            "-s",
            "http://localhost:11434/api/embeddings",
            "-H",
            "Content-Type: application/json",
            "-d",
            json.dumps({
                "model": MODELO,
                "prompt": texto
            })
        ],
        capture_output=True,
        text=True,
        check=True
    )

    dados = json.loads(resultado.stdout)

    if "embedding" not in dados:
        raise RuntimeError(f"Erro ao gerar embedding: {dados}")

    return dados["embedding"]
