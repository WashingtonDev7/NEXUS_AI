"""
Memória vetorial da NEXUS_AI.

Camada ChromaDB independente da memória SQLite.
Não substitui a memória existente.
"""

from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings


# ------------------------------------------------------------
# Configuração
# ------------------------------------------------------------

RAIZ = Path(__file__).resolve().parent.parent

DIRETORIO_CHROMA = RAIZ / "memoria" / "chroma_db"

COLECAO = "nexus_memoria"

MODELO_EMBEDDINGS = (
    "sentence-transformers/"
    "paraphrase-multilingual-MiniLM-L12-v2"
)


# ------------------------------------------------------------
# Embeddings
# ------------------------------------------------------------

_embeddings = None
_vector_store = None


def _obter_embeddings():
    global _embeddings

    if _embeddings is None:
        print(
            f"NEXUS: carregando embeddings semânticos: "
            f"{MODELO_EMBEDDINGS}"
        )

        _embeddings = HuggingFaceEmbeddings(
            model_name=MODELO_EMBEDDINGS
        )

        print("NEXUS: embeddings semânticos carregados.")

    return _embeddings


# ------------------------------------------------------------
# ChromaDB
# ------------------------------------------------------------

def _obter_banco():
    global _vector_store

    if _vector_store is None:
        DIRETORIO_CHROMA.mkdir(
            parents=True,
            exist_ok=True
        )

        print("NEXUS: carregando memória vetorial ChromaDB...")

        _vector_store = Chroma(
            collection_name=COLECAO,
            embedding_function=_obter_embeddings(),
            persist_directory=str(DIRETORIO_CHROMA),
        )

        print("NEXUS: memória vetorial pronta.")

    return _vector_store


# ------------------------------------------------------------
# Adicionar conhecimento
# ------------------------------------------------------------

def adicionar_conhecimento(
    texto: str,
    fonte: str = "memoria"
):
    """
    Adiciona conhecimento à memória vetorial.
    """

    if not texto or not texto.strip():
        raise ValueError(
            "Não é possível adicionar texto vazio."
        )

    documento = Document(
        page_content=texto.strip(),
        metadata={
            "source": fonte
        },
    )

    banco = _obter_banco()

    banco.add_documents(
        documents=[documento]
    )

    return True


# ------------------------------------------------------------
# Busca semântica
# ------------------------------------------------------------

def buscar_semantico(
    pergunta: str,
    limite: int = 3
):
    """
    Recupera conhecimentos semanticamente relacionados
    à pergunta.
    """

    if not pergunta or not pergunta.strip():
        return []

    banco = _obter_banco()

    documentos = banco.similarity_search(
        pergunta.strip(),
        k=limite,
    )

    return documentos


def contexto_semantico(
    pergunta: str,
    limite: int = 3
):
    """
    Retorna os conhecimentos recuperados como contexto textual.
    """

    documentos = buscar_semantico(
        pergunta,
        limite=limite
    )

    if not documentos:
        return "Nenhum conhecimento semântico encontrado."

    partes = []

    for documento in documentos:
        fonte = documento.metadata.get(
            "source",
            "desconhecida"
        )

        partes.append(
            f"[Fonte: {fonte}]\n"
            f"{documento.page_content}"
        )

    return "\n\n".join(partes)
