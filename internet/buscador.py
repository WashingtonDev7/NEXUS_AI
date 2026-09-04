"""
Buscador principal da NEXUS_AI.

ROTEAMENTO:

PESQUISA COMUM
    1. Whoogle
    2. DuckDuckGo
    3. Bing

PESQUISA TOR / ONION
    1. Ahmia
    2. Torch
    3. Onion Search API

No modo TOR:
    - até 20 resultados por provedor
    - remove URLs duplicadas
    - normaliza os formatos retornados
"""

from typing import List, Any


TOR_RESULTADOS_POR_PROVEDOR = 20


# ============================================================
# DETECÇÃO TOR / ONION
# ============================================================

def _eh_pesquisa_tor(query: str) -> bool:
    texto = (query or "").lower().strip()

    indicadores = (
        ".onion",
        "rede tor",
        "rede onion",
        "na tor",
        "no tor",
        "pela tor",
        "via tor",
        "dark web",
        "darkweb",
        "deep web",
        "deepweb",
        "serviços onion",
        "sites onion",
        "links onion",
    )

    return any(indicador in texto for indicador in indicadores)


# ============================================================
# NORMALIZAÇÃO
# ============================================================

def _extrair_url(resultado: Any) -> str:

    if isinstance(resultado, str):
        return resultado.strip()

    if isinstance(resultado, dict):
        return str(resultado.get("url", "")).strip()

    return ""


def _normalizar_resultados(resultados: List[Any]) -> List[str]:

    finais = []
    vistos = set()

    for resultado in resultados:

        url = _extrair_url(resultado)

        if not url:
            continue

        url = url.split("#", 1)[0].strip()

        chave = url.lower()

        if chave in vistos:
            continue

        vistos.add(chave)
        finais.append(url)

    return finais


# ============================================================
# PESQUISA TOR / ONION
# ============================================================

def _pesquisar_tor(query: str) -> List[str]:

    print("")
    print("   ========================================")
    print("   MODO PESQUISA NA REDE TOR / ONION")
    print("   ========================================")
    print(
        f"   Limite por provedor: "
        f"{TOR_RESULTADOS_POR_PROVEDOR}"
    )

    todos = []

    # --------------------------------------------------------
    # AHMIA
    # --------------------------------------------------------

    try:

        from internet.buscador_ahmia import pesquisar_ahmia

        print("")
        print("   [TOR 1/3] Consultando Ahmia...")

        resultados = pesquisar_ahmia(
            query,
            TOR_RESULTADOS_POR_PROVEDOR
        )

        print(
            f"   Ahmia retornou "
            f"{len(resultados)} resultado(s)."
        )

        todos.extend(resultados)

    except Exception as erro:

        print(
            f"   Ahmia erro: {erro}"
        )

    # --------------------------------------------------------
    # TORCH
    # --------------------------------------------------------

    try:

        from internet.buscador_torch import pesquisar_torch

        print("")
        print("   [TOR 2/3] Consultando Torch...")

        resultados = pesquisar_torch(
            query,
            TOR_RESULTADOS_POR_PROVEDOR
        )

        print(
            f"   Torch retornou "
            f"{len(resultados)} resultado(s)."
        )

        todos.extend(resultados)

    except Exception as erro:

        print(
            f"   Torch erro: {erro}"
        )

    # --------------------------------------------------------
    # ONION SEARCH API
    # --------------------------------------------------------

    try:

        from internet.buscador_onion_api import pesquisar_onion_api

        print("")
        print("   [TOR 3/3] Consultando Onion Search API...")

        resultados = pesquisar_onion_api(
            query,
            max_results=TOR_RESULTADOS_POR_PROVEDOR
        )

        print(
            f"   Onion API retornou "
            f"{len(resultados)} resultado(s)."
        )

        todos.extend(resultados)

    except Exception as erro:

        print(
            f"   Onion API erro: {erro}"
        )

    # --------------------------------------------------------
    # CONSOLIDAÇÃO
    # --------------------------------------------------------

    total_bruto = len(todos)

    resultados_finais = _normalizar_resultados(
        todos
    )

    duplicados = (
        total_bruto -
        len(resultados_finais)
    )

    print("")
    print("   ========================================")
    print("   CONSOLIDAÇÃO TOR")
    print("   ========================================")

    print(
        f"   Resultados brutos: {total_bruto}"
    )

    print(
        f"   Duplicados removidos: {duplicados}"
    )

    print(
        f"   Resultados únicos: "
        f"{len(resultados_finais)}"
    )

    return resultados_finais


# ============================================================
# PESQUISA COMUM
# ============================================================

def _pesquisar_comum(
    query: str,
    max_results: int
) -> List[str]:

    # --------------------------------------------------------
    # 1. SEARXNG
    # --------------------------------------------------------

    try:

        from internet.buscador_searxng import pesquisar_searxng

        print("   Consultando SearXNG...")

        resultados = pesquisar_searxng(
            query,
            max_results
        )

        if resultados:

            print(
                f"   SearXNG encontrou "
                f"{len(resultados)} resultado(s)"
            )

            return _normalizar_resultados(
                resultados
            )

        print(
            "   SearXNG n?o encontrou resultados."
        )

    except Exception as erro:

        print(
            f"   SearXNG erro: {erro}"
        )

    # --------------------------------------------------------
    # 2. WHOOGlE
    # --------------------------------------------------------

    try:

        from internet.buscador_whoogle import buscador

        if buscador.disponivel():

            print("   Whoogle disponível")
            print("   Consultando Whoogle...")

            resultados = buscador.pesquisar_links(
                query,
                max_results
            )

            if resultados:

                print(
                    f"   Whoogle encontrou "
                    f"{len(resultados)} resultado(s)"
                )

                return _normalizar_resultados(
                    resultados
                )

            print(
                "   Whoogle não encontrou resultados."
            )

        else:

            print(
                "   Whoogle indisponível."
            )

    except Exception as erro:

        print(
            f"   Whoogle erro: {erro}"
        )

    # --------------------------------------------------------
    # 3. DUCKDUCKGO
    # --------------------------------------------------------

    try:

        from internet.buscador_ddg import pesquisar_ddg

        print(
            "   Consultando DuckDuckGo..."
        )

        resultados = pesquisar_ddg(
            query,
            max_results
        )

        if resultados:

            print(
                f"   DuckDuckGo encontrou "
                f"{len(resultados)} resultado(s)"
            )

            return _normalizar_resultados(
                resultados
            )

        print(
            "   DuckDuckGo não encontrou resultados."
        )

    except Exception as erro:

        print(
            f"   DuckDuckGo erro: {erro}"
        )

    # --------------------------------------------------------
    # 4. BING
    # --------------------------------------------------------

    try:

        from internet.buscador_bing import pesquisar_bing

        print(
            "   Consultando Bing..."
        )

        resultados = pesquisar_bing(
            query,
            max_results
        )

        if resultados:

            print(
                f"   Bing encontrou "
                f"{len(resultados)} resultado(s)"
            )

            return _normalizar_resultados(
                resultados
            )

        print(
            "   Bing não encontrou resultados."
        )

    except Exception as erro:

        print(
            f"   Bing erro: {erro}"
        )

    print(
        "   Nenhum provedor encontrou resultados."
    )

    return []


# ============================================================
# API PRINCIPAL
# ============================================================

def pesquisar(
    query: str,
    max_results: int = 5
) -> List[str]:

    print(
        f"NEXUS pesquisando: {query}"
    )

    if not query or not query.strip():

        print(
            "   Consulta vazia."
        )

        return []

    query = query.strip()

    # --------------------------------------------------------
    # TOR / ONION
    # --------------------------------------------------------

    if _eh_pesquisa_tor(query):

        print(
            "   Roteador: pesquisa TOR/ONION detectada."
        )

        return _pesquisar_tor(query)

    # --------------------------------------------------------
    # PESQUISA COMUM
    # --------------------------------------------------------

    return _pesquisar_comum(
        query,
        max_results
    )
