"""
Gerador de embeddings da NEXUS_AI.

Usa sentence-transformers localmente.
Não depende do Ollama.
"""

from sentence_transformers import SentenceTransformer
import numpy as np


_modelo = None

_MODELO_NOME = (
    "sentence-transformers/"
    "paraphrase-multilingual-MiniLM-L12-v2"
)


def _obter_modelo():
    """Carrega o modelo uma única vez."""

    global _modelo

    if _modelo is None:
        print(
            f"🔄 Carregando modelo de embeddings: "
            f"{_MODELO_NOME}"
        )

        _modelo = SentenceTransformer(_MODELO_NOME)

        print(
            "✅ Modelo de embeddings carregado!"
        )

    return _modelo


def gerar_embedding(texto):
    """
    Gera um vetor semântico para um texto.
    """

    if not texto or not texto.strip():
        raise ValueError(
            "Texto vazio para gerar embedding."
        )

    modelo = _obter_modelo()

    embedding = modelo.encode(
        texto,
        convert_to_numpy=True,
        normalize_embeddings=False
    )

    if isinstance(embedding, np.ndarray):
        return embedding.tolist()

    return list(embedding)


def gerar_embeddings(textos):
    """
    Gera embeddings para vários textos.
    """

    if not textos:
        return []

    modelo = _obter_modelo()

    embeddings = modelo.encode(
        textos,
        convert_to_numpy=True,
        normalize_embeddings=False
    )

    if isinstance(embeddings, np.ndarray):
        return embeddings.tolist()

    return [list(v) for v in embeddings]