"""
Motor semântico de contexto da NEXUS_AI.

Usa o BGE-M3 para compreender o significado das mensagens,
independentemente da forma como o usuário escreveu.

Exemplo:

    "Quem criou você?"
    "Quem desenvolveu a NEXUS?"
    "Qual pessoa foi responsável pela sua criação?"

podem representar a mesma intenção.
"""

from typing import Dict, List, Tuple
import numpy as np
from FlagEmbedding import BGEM3FlagModel


# ============================================================
# CONFIGURAÇÃO
# ============================================================

MODELO = "BAAI/bge-m3"

_modelo = None


# ============================================================
# INTENÇÕES SEMÂNTICAS
# ============================================================

INTENCOES = {
    "identificar_criador": [
        "quem criou a NEXUS_AI",
        "quem desenvolveu a NEXUS_AI",
        "quem é o criador da NEXUS_AI",
        "quem está por trás da criação da NEXUS_AI",
        "qual pessoa criou essa inteligência artificial",
    ],

    "memoria_usuario": [
        "o que você lembra sobre mim",
        "qual é meu nome",
        "o que você sabe sobre mim",
        "quais informações você guardou sobre mim",
        "você lembra das coisas que eu falei",
    ],

    "programacao": [
        "quero programar",
        "preciso de ajuda com código",
        "tenho um erro no Python",
        "quero modificar um programa",
        "como implementar essa função",
    ],

    "pesquisa": [
        "pesquise essa informação",
        "procure informações na internet",
        "quero saber informações atuais",
        "qual é a informação mais recente",
        "pesquise sobre esse assunto",
    ],

    "gerar_imagem": [
        "crie uma imagem",
        "gere uma foto",
        "faça um desenho",
        "quero criar uma imagem",
        "produza uma imagem",
    ],

    "gerar_video": [
        "crie um vídeo",
        "gere um vídeo",
        "faça uma animação",
        "quero criar um filme",
        "produza um vídeo",
    ],

    "conversa": [
        "olá",
        "oi",
        "tudo bem",
        "como você está",
        "vamos conversar",
    ],
}


# ============================================================
# CARREGAMENTO DO MODELO
# ============================================================

def obter_modelo():
    """
    Carrega o BGE-M3 somente na primeira utilização.
    """

    global _modelo

    if _modelo is None:
        print("NEXUS_AI: Carregando motor semântico BGE-M3...")

        _modelo = BGEM3FlagModel(
            MODELO,
            use_fp16=False,
        )

        print("NEXUS_AI: Motor semântico pronto!")

    return _modelo


# ============================================================
# SIMILARIDADE
# ============================================================

def similaridade(vetor_a, vetor_b) -> float:
    """
    Calcula similaridade de cosseno entre dois embeddings.
    """

    vetor_a = np.asarray(vetor_a)
    vetor_b = np.asarray(vetor_b)

    norma_a = np.linalg.norm(vetor_a)
    norma_b = np.linalg.norm(vetor_b)

    if norma_a == 0 or norma_b == 0:
        return 0.0

    return float(
        np.dot(vetor_a, vetor_b)
        / (norma_a * norma_b)
    )


# ============================================================
# CRIAÇÃO DOS EMBEDDINGS
# ============================================================

def gerar_embedding(texto: str):
    """
    Converte um texto em representação semântica.
    """

    modelo = obter_modelo()

    resultado = modelo.encode(
        [texto],
        batch_size=1,
        max_length=512,
    )

    return resultado["dense_vecs"][0]


# ============================================================
# COMPREENSÃO DE CONTEXTO
# ============================================================

def compreender_contexto(
    texto: str,
    limite: float = 0.45,
) -> Dict:
    """
    Identifica semanticamente a intenção da mensagem.

    Retorna:

        {
            "intencao": "...",
            "confianca": 0.XX,
            "texto": "...",
        }
    """

    embedding_usuario = gerar_embedding(texto)

    melhores: List[Tuple[str, float, str]] = []

    for intencao, exemplos in INTENCOES.items():

        embeddings = modelo_embeddings(exemplos)

        for exemplo, embedding in zip(
            exemplos,
            embeddings,
        ):
            score = similaridade(
                embedding_usuario,
                embedding,
            )

            melhores.append(
                (
                    intencao,
                    score,
                    exemplo,
                )
            )

    melhores.sort(
        key=lambda item: item[1],
        reverse=True,
    )

    melhor_intencao, melhor_score, melhor_exemplo = melhores[0]

    if melhor_score < limite:
        melhor_intencao = "desconhecida"

    return {
        "intencao": melhor_intencao,
        "confianca": round(melhor_score, 4),
        "texto": texto,
        "exemplo_semelhante": melhor_exemplo,
    }


# ============================================================
# CACHE DOS EMBEDDINGS DAS INTENÇÕES
# ============================================================

_CACHE_EMBEDDINGS = None


def modelo_embeddings(exemplos):
    """
    Gera embeddings dos exemplos das intenções.

    Os resultados ficam em cache para evitar
    recalcular tudo a cada pergunta.
    """

    global _CACHE_EMBEDDINGS

    chave = tuple(exemplos)

    if not hasattr(modelo_embeddings, "_cache"):
        modelo_embeddings._cache = {}

    cache = modelo_embeddings._cache

    if chave not in cache:

        modelo = obter_modelo()

        resultado = modelo.encode(
            exemplos,
            batch_size=4,
            max_length=512,
        )

        cache[chave] = resultado["dense_vecs"]

    return cache[chave]


# ============================================================
# TESTE DIRETO
# ============================================================

if __name__ == "__main__":

    print("\n=== MOTOR DE CONTEXTO DA NEXUS_AI ===\n")

    perguntas = [
        "Quem criou você?",
        "Qual pessoa desenvolveu essa inteligência?",
        "Você lembra meu nome?",
        "Estou com um erro no Python",
        "Quero criar uma imagem",
        "Procure informações atuais sobre isso",
        "Oi NEXUS",
    ]

    for pergunta in perguntas:

        resultado = compreender_contexto(pergunta)

        print("\nPergunta:")
        print(pergunta)

        print("Intenção:")
        print(resultado["intencao"])

        print("Confiança:")
        print(resultado["confianca"])

        print("Exemplo semelhante:")
        print(resultado["exemplo_semelhante"])
