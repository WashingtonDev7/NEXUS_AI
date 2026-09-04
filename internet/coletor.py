"""
Coletor de conteúdo da NEXUS_AI.

Web normal:
    Trafilatura

Rede Tor / .onion:
    requests + SOCKS5 do Tor Browser
    127.0.0.1:9150

Depois do download, o conteúdo HTML é processado
pelo Trafilatura normalmente.
"""

import json
from urllib.parse import urlparse

import requests
import trafilatura
from trafilatura.settings import use_config


# ============================================================
# CONFIGURAÇÃO
# ============================================================

TOR_SOCKS5 = "socks5h://127.0.0.1:9150"

TOR_PROXIES = {
    "http": TOR_SOCKS5,
    "https": TOR_SOCKS5,
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,"
        "application/xml;q=0.9,*/*;q=0.8"
    ),
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
}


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
# DETECÇÃO .ONION
# ============================================================

def _eh_onion(url: str) -> bool:
    """Verifica se a URL pertence à rede Onion."""

    try:
        hostname = urlparse(url).hostname

        if not hostname:
            return False

        return hostname.lower().endswith(".onion")

    except Exception:
        return False


# ============================================================
# DOWNLOAD WEB NORMAL
# ============================================================

def _baixar_web(url: str) -> str | None:
    """Baixa uma página normal usando Trafilatura."""

    try:

        downloaded = trafilatura.fetch_url(
            url,
            no_ssl=True,
            config=config,
        )

        return downloaded

    except Exception as erro:

        print(
            f"  → Erro Trafilatura: {erro}"
        )

        return None


# ============================================================
# DOWNLOAD TOR
# ============================================================

def _baixar_onion(url: str) -> str | None:
    """
    Baixa uma página .onion através do SOCKS5 do Tor Browser.
    """

    try:

        print(
            "  → Fonte .onion detectada."
        )

        print(
            f"  → Usando Tor SOCKS5: "
            f"127.0.0.1:9150"
        )

        response = requests.get(
            url,
            headers=HEADERS,
            proxies=TOR_PROXIES,
            timeout=45,
            allow_redirects=True,
        )

        print(
            f"  → Tor HTTP {response.status_code} "
            f"({len(response.content)} bytes)"
        )

        if response.status_code != 200:

            print(
                "  → Servidor Onion retornou "
                f"HTTP {response.status_code}."
            )

            return None

        if not response.text:

            print(
                "  → Resposta Onion vazia."
            )

            return None

        return response.text

    except requests.RequestException as erro:

        print(
            f"  → Erro ao acessar .onion pelo Tor: {erro}"
        )

        return None

    except Exception as erro:

        print(
            f"  → Erro inesperado no acesso Onion: {erro}"
        )

        return None


# ============================================================
# COLETAR CONTEÚDO
# ============================================================

def coletar(
    url: str,
    formato: str = "txt",
) -> str | None:
    """
    Baixa uma página e retorna seu conteúdo principal limpo.

    URLs normais:
        Trafilatura

    URLs .onion:
        Tor SOCKS5 + requests

    formatos:
        txt
        markdown
        json
    """

    try:

        print(
            f"NEXUS coletor: {url}"
        )

        # ----------------------------------------------------
        # DOWNLOAD
        # ----------------------------------------------------

        if _eh_onion(url):

            downloaded = _baixar_onion(url)

        else:

            downloaded = _baixar_web(url)

        if not downloaded:

            print(
                "  → Não foi possível baixar a página."
            )

            return None

        # ----------------------------------------------------
        # EXTRAÇÃO
        # ----------------------------------------------------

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
                f"  → Conteúdo muito pequeno: "
                f"{len(resultado)} caracteres."
            )

            return None

        print(
            f"  → Conteúdo extraído: "
            f"{len(resultado)} caracteres."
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

    Também suporta URLs .onion através do Tor.
    """

    try:

        if _eh_onion(url):

            downloaded = _baixar_onion(url)

        else:

            downloaded = _baixar_web(url)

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
