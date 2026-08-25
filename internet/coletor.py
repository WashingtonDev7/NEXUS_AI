"""
Coletor de conteúdo da NEXUS_AI.

Usa Trafilatura para extrair somente o conteúdo principal
das páginas encontradas pelo mecanismo de busca.
"""

import json

import trafilatura
from trafilatura.settings import use_config


# ============================================================
# CONFIGURAÇÃO
# ============================================================

config = use_config()

config.set(
    "DEFAULT",
    "EXTRACTION_TIMEOUT",
    "0",
)

config.set(
    "DEFAULT",
    "MIN_EXTRACTED_SIZE",
    "150",
)


# ============================================================
# COLETAR CONTEÚDO
# ============================================================

def coletar(
    url: str,
    formato: str = "txt",
) -> str | None:
    """
    Baixa uma página e retorna seu conteúdo principal limpo.

    formatos:
        txt
        markdown
        json
    """

    try:
        print(
            f"NEXUS coletor: {url}"
        )

        downloaded = trafilatura.fetch_url(
            url,
            no_ssl=True,
            config=config,
        )

        if not downloaded:
            print(
                "  → Trafilatura não conseguiu baixar a página."
            )
            return None

        resultado = trafilatura.extract(
            downloaded,
            url=url,
            output_format=formato,
            include_comments=False,
            include_tables=True,
            include_images=False,
            include_links=False,
            favor_precision=True,
            with_metadata=False,
            config=config,
        )

        if not resultado:
            print(
                "  → Nenhum conteúdo principal encontrado."
            )
            return None

        resultado = resultado.strip()

        if len(resultado) < 150:
            print(
                f"  → Conteúdo muito pequeno: {len(resultado)} caracteres."
            )
            return None

        print(
            f"  → Conteúdo extraído: {len(resultado)} caracteres."
        )

        return resultado

    except Exception as erro:
        print(
            f"  → NEXUS coletor erro: {erro}"
        )
        return None


# ============================================================
# COLETAR COM METADADOS
# ============================================================

def coletar_com_meta(
    url: str,
) -> dict | None:
    """
    Extrai conteúdo junto com metadados da página.
    """

    try:
        downloaded = trafilatura.fetch_url(
            url,
            no_ssl=True,
            config=config,
        )

        if not downloaded:
            return None

        data = trafilatura.extract(
            downloaded,
            url=url,
            output_format="json",
            include_comments=False,
            include_tables=True,
            include_images=False,
            include_links=False,
            favor_precision=True,
            with_metadata=True,
            config=config,
        )

        if not data:
            return None

        resultado = json.loads(data)

        return resultado

    except Exception as erro:
        print(
            f"  → Erro ao coletar metadados: {erro}"
        )
        return None
