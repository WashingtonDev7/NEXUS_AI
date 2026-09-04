import sys
from internet.buscador_onion_api import pesquisar_onion_api

def main():
    if len(sys.argv) < 2:
        print("Uso: python nexus_search.py \"sua pesquisa\"")
        return

    consulta = " ".join(sys.argv[1:])
    resultados = pesquisar_onion_api(consulta, 50, 50)

    print(f"\n=== NEXUS ONION SEARCH ===")
    print(f"Consulta: {consulta}")
    print(f"Resultados: {len(resultados)}\n")

    for i, r in enumerate(resultados, 1):
        print(f"[{i}] {r.get('title', '')}")
        print(f"    {r.get('url', '')}")
        contexto = r.get("context", "")
        if contexto:
            print(f"    {contexto[:300]}")
        print()

if __name__ == "__main__":
    main()
