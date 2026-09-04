"""
Ponte DSPy da NEXUS_AI.

DSPy atua como camada de programacao/orquestracao
sobre o modelo DeepHat disponibilizado pelo llama-server.
"""

import dspy


# ==========================================================
# CONFIGURACAO
# ==========================================================

MODEL = r"F:\NEXUS\models\DeepHat\DeepHat-V1-7B.Q4_K_M.gguf"
API_BASE = "http://127.0.0.1:8080/v1"


lm = dspy.LM(
    model=f"openai/{MODEL}",
    api_base=API_BASE,
    api_key="no-key-required",
    temperature=0.2,
    max_tokens=4096,
)

dspy.configure(lm=lm)


# ==========================================================
# ASSINATURA DA NEXUS
# ==========================================================

class ResponderNexus(dspy.Signature):
    """
    Responde perguntas utilizando o contexto fornecido pela NEXUS.
    """

    pergunta: str = dspy.InputField(
        desc="Pergunta ou solicitacao do usuario."
    )

    contexto: str = dspy.InputField(
        desc="Contexto recuperado pela memoria, RAG ou enciclopedia."
    )

    resposta: str = dspy.OutputField(
        desc="Resposta clara, util e fundamentada no contexto."
    )


# ==========================================================
# PROGRAMA DSPy
# ==========================================================

_responder = dspy.Predict(ResponderNexus)


def responder(pergunta: str, contexto: str = "") -> str:
    """
    Envia pergunta + contexto para o programa DSPy
    utilizando o DeepHat atraves do llama-server.
    """

    resultado = _responder(
        pergunta=pergunta,
        contexto=contexto or "Nenhum contexto adicional foi fornecido."
    )

    return resultado.resposta.strip()
