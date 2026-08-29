from pathlib import Path

path = Path("cerebro/decisor.py")
texto = path.read_text(encoding="utf-8")

# 1. Atualiza o Literal de origem para aceitar mdia.
texto = texto.replace(
'''Origem = Literal[
    "memoria",
    "conhecimento",
    "internet",
    "conversa",
    "memoria+internet"
]
''',
'''Origem = Literal[
    "memoria",
    "conhecimento",
    "internet",
    "conversa",
    "memoria+internet",
    "imagem",
    "video",
]
''',
1,
)

# 2. Inserir rota explcita de imagem/vdeo antes das regras de memria.
marcador = '''        pergunta = (getattr(estado, "pergunta", "") or "").lower().strip()
        intencao = getattr(estado, "intencao", "conversa") or "conversa"

'''

bloco = '''        pergunta = (getattr(estado, "pergunta", "") or "").lower().strip()
        intencao = getattr(estado, "intencao", "conversa") or "conversa"

        # ======================================================
        # MDIA: intenão visual deve ir diretamente para mdia
        # ======================================================

        if intencao == "imagem":
            return Decisao(
                origem="imagem",
                confianca_minima=0.40,
                motivo="Intenão classificada como geraão de imagem",
            )

        if intencao == "video":
            return Decisao(
                origem="video",
                confianca_minima=0.40,
                motivo="Intenão classificada como geraão de vdeo",
            )

'''

if bloco.strip() in texto:
    print("Rotas de mdia j estão presentes.")
else:
    if marcador not in texto:
        raise SystemExit(
            "ERRO: ponto de inserão do DecisorNexus não encontrado."
        )

    texto = texto.replace(
        marcador,
        bloco,
        1,
    )

path.write_text(texto, encoding="utf-8")

print("OK: DecisorNexus agora roteia imagem e vdeo diretamente.")
