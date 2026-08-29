from pathlib import Path

path = Path("cerebro/executor.py")
texto = path.read_text(encoding="utf-8")

anchor = '''        provedor = self.roteador.escolher(
            estado.pergunta
        )
'''

snippet = '''        contexto_evomas = (
            (getattr(estado, "metadados", {}) or {})
            .get("experiencia_evolutiva", "")
        )

        if contexto_evomas:
            prompt += (
                "\\n\\n=== EXPERIÊNCIA EVOLUTIVA DA NEXUS ===\\n"
                "Use esta experiência anterior como referência para "
                "melhorar a estratégia da resposta.\\n"
                "Não trate a experiência como verdade factual.\\n"
                f"{contexto_evomas}\\n"
                "=== FIM DA EXPERIÊNCIA EVOLUTIVA ===\\n"
            )
            print("  → Contexto EvoMAS aplicado ao prompt.")

'''

quantidade = texto.count(anchor)

if quantidade != 2:
    raise SystemExit(
        f"ERRO: esperadas 2 ocorrências do ponto de integração; "
        f"encontradas {quantidade}."
    )

texto = texto.replace(anchor, snippet + anchor)

path.write_text(texto, encoding="utf-8")

print("OK: EvoMAS conectado aos 2 caminhos de geração textual.")
