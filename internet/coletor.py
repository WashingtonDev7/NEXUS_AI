"""
Coletor de conteúdo de páginas web da NEXUS.
"""

import requests
from bs4 import BeautifulSoup


def coletar(url: str) -> str:
    try:
        resposta = requests.get(
            url,
            timeout=12,
            headers={
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) NEXUS_AI/2.0"
            },
            allow_redirects=True
        )
        resposta.raise_for_status()

        # Tenta detectar encoding
        if resposta.encoding is None or resposta.encoding.lower() == "iso-8859-1":
            resposta.encoding = resposta.apparent_encoding or "utf-8"

        pagina = BeautifulSoup(resposta.text, "html.parser")

        # Remove elementos inúteis
        for tag in pagina([
            "script", "style", "noscript", "svg", "nav",
            "footer", "header", "aside", "form", "iframe",
            "button", "input"
        ]):
            tag.decompose()

        # Remove por classes/ids comuns de lixo
        palavras_lixo = [
            "advert", "ads", "publicidade", "banner", "newsletter",
            "assinatura", "subscribe", "cookie", "menu", "sidebar",
            "footer", "header", "nav", "popup", "modal", "share"
        ]
        for el in pagina.find_all(True):
            classes = " ".join(el.get("class", [])).lower()
            id_ = (el.get("id") or "").lower()
            if any(p in classes or p in id_ for p in palavras_lixo):
                el.decompose()

        # Prioriza conteúdo principal
        principal = (
            pagina.find("article")
            or pagina.find("main")
            or pagina.find(attrs={"role": "main"})
        )

        if principal:
            texto = principal.get_text(separator=" ", strip=True)
            titulo = principal.find("h1")
        else:
            texto = pagina.get_text(separator=" ", strip=True)
            titulo = pagina.find("h1")

        if titulo:
            titulo_txt = titulo.get_text(" ", strip=True)
            if titulo_txt and titulo_txt not in texto:
                texto = titulo_txt + " " + texto

        # Limpa espaços
        texto = " ".join(texto.split())

        if len(texto) < 200:
            return ""

        # Filtra páginas de erro
        erros = [
            "access denied", "403 forbidden", "404 not found",
            "enable javascript", "captcha", "verify you are human",
            "page not found", "error occurred", "just a moment"
        ]
        if any(e in texto.lower() for e in erros):
            return ""

        # Limita tamanho
        return texto[:8000]

    except Exception:
        return ""
