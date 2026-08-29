from pathlib import Path

path = Path("internet/buscador.py")
texto = path.read_text(encoding="utf-8")

backup = path.with_name(
    "buscador.py.before_tavily"
)

if not backup.exists():
    backup.write_text(
        texto,
        encoding="utf-8"
    )

# Evita inserir duas vezes.
marcador = "# TAVILY_NEXUS_INTEGRADO"

if marcador in texto:
    print("Tavily j est integrado.")
    raise SystemExit(0)

# Procura a funão principal.
assinatura = "def pesquisar(query: str, max_results: int = 5)"

pos = texto.find(assinatura)

if pos == -1:
    raise SystemExit(
        "ERRO: funão pesquisar(query, max_results) não encontrada."
    )

inicio_corpo = texto.find("\n", pos)

if inicio_corpo == -1:
    raise SystemExit(
        "ERRO: não foi possvel localizar o corpo da funão pesquisar."
    )

bloco = '''
    # TAVILY_NEXUS_INTEGRADO
    # Tavily  o primeiro motor; o buscador original
    # continua funcionando como fallback.

    try:
        from internet.buscador_tavily import buscador as buscador_tavily

        print("   Consultando Tavily...")

        resultados_tavily = buscador_tavily.pesquisar_links(
            query,
            max_results,
        )

        if resultados_tavily:
            print(
                f"   Tavily encontrou "
                f"{len(resultados_tavily)} resultado(s)"
            )
            return resultados_tavily

        print("   Tavily não encontrou resultados; usando fallback.")

    except Exception as erro:
        print(f"   Tavily erro: {erro}; usando fallback.")
'''

texto = (
    texto[:inicio_corpo + 1]
    + bloco
    + texto[inicio_corpo + 1:]
)

path.write_text(
    texto,
    encoding="utf-8"
)

print("OK: Tavily integrado como primeiro buscador.")
print(f"Backup: {backup}")
