from FlagEmbedding import BGEM3FlagModel
import numpy as np

print("Carregando BGE-M3...")

model = BGEM3FlagModel(
    "BAAI/bge-m3",
    use_fp16=False
)

frases = [
    "Quem criou você?",
    "Quem desenvolveu a NEXUS_AI?",
    "Qual pessoa foi responsável pela criação dessa inteligência?",
    "Quem está por trás da criação da NEXUS?",
    "De quem foi a ideia da NEXUS_AI?",
    "Qual é o nome do meu cachorro?",
]

print("\nGerando embeddings...")

embeddings = model.encode(
    frases,
    batch_size=2,
    max_length=512
)["dense_vecs"]


def similaridade(a, b):
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)

    return float(np.dot(a, b))


print("\n=== SIMILARIDADE SEMÂNTICA ===\n")

referencia = embeddings[0]

for i in range(1, len(frases)):
    score = similaridade(referencia, embeddings[i])

    print(f"{score:.4f} | {frases[i]}")
