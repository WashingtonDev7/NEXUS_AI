from pathlib import Path

path = Path("evolucao/evo_mas.py")
texto = path.read_text(encoding="utf-8")

antigo = '''        contexto = (
            "Experiência evolutiva anterior encontrada: "
            f"resultado={anterior.resultado_novo:.2%}; "
            f"aprendizado={anterior.aprendizado}"
        )

        estado.metadados[
            "experiencia_evolutiva"
        ] = contexto

        estado.adicionar_info(
            contexto,
            origem="evomas",
        )
'''

novo = '''        # Guarda explicitamente a melhor estratgia encontrada.
        estado.metadados[
            "melhor_experiencia_evolutiva"
        ] = anterior

        estado.metadados[
            "estrategia_evolutiva"
        ] = anterior.acao

        contexto = (
            "Experiência evolutiva anterior encontrada. "
            f"Resultado={anterior.resultado_novo:.2%}. "
            f"Estratgia que funcionou: {anterior.acao}. "
            f"Aprendizado: {anterior.aprendizado}"
        )

        estado.metadados[
            "experiencia_evolutiva"
        ] = contexto

        estado.adicionar_info(
            (
                "EvoMAS: estratgia anterior recuperada. "
                f"score={anterior.resultado_novo:.2%}"
            ),
            origem="evomas",
        )
'''

if antigo not in texto:
    raise SystemExit(
        "ERRO: bloco esperado do mtodo orientar() não foi encontrado."
    )

texto = texto.replace(antigo, novo, 1)

path.write_text(texto, encoding="utf-8")

print("OK: EvoMAS agora recupera e expõe a melhor estratgia anterior.")
