import dspy


MODEL = r"F:\NEXUS\models\DeepHat\DeepHat-V1-7B.Q4_K_M.gguf"


# O llama-server disponibiliza uma API compatível com OpenAI.
lm = dspy.LM(
    model=f"openai/{MODEL}",
    api_base="http://127.0.0.1:8080/v1",
    api_key="no-key-required",
    temperature=0.2,
    max_tokens=150,
)

dspy.configure(lm=lm)


class Responder(dspy.Signature):
    """Responde perguntas de forma clara e objetiva."""

    pergunta: str = dspy.InputField()
    resposta: str = dspy.OutputField()


programa = dspy.Predict(Responder)


pergunta = "O que é o Stanford DSPy?"

resultado = programa(pergunta=pergunta)

print("\n" + "=" * 60)
print("LABORATÓRIO DSPy + DEEPHAT")
print("=" * 60)
print(f"\nPergunta: {pergunta}")
print(f"\nResposta:\n{resultado.resposta}")
print("\n" + "=" * 60)