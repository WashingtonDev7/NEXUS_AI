import requests
from bs4 import BeautifulSoup


def coletar(url):

    try:

        resposta = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 "
                    "(X11; Linux x86_64) "
                    "AppleWebKit/537.36 "
                    "(KHTML, like Gecko) "
                    "Chrome/131.0 Safari/537.36"
                ),
                "Accept": (
                    "text/html,application/xhtml+xml,"
                    "application/xml;q=0.9,*/*;q=0.8"
                ),
                "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"
            }
        )

        resposta.raise_for_status()

        pagina = BeautifulSoup(
            resposta.text,
            "html.parser"
        )

        # Remove elementos que não são conteúdo.
        for elemento in pagina([
            "script",
            "style",
            "noscript",
            "svg",
            "nav",
            "footer",
            "header",
            "aside",
            "form",
            "iframe"
        ]):

            elemento.decompose()

        # Tenta encontrar o conteúdo principal.
        principal = (
            pagina.find("article")
            or pagina.find("main")
            or pagina.find("body")
        )

        if not principal:
            return ""

        texto = principal.get_text(
            separator=" ",
            strip=True
        )

        # Normaliza espaços.
        texto = " ".join(
            texto.split()
        )

        if len(texto) < 200:
            return ""

        # Proteção contra páginas de erro.
        mensagens_erro = [
            "access denied",
            "403 forbidden",
            "404 not found",
            "enable javascript",
            "captcha",
            "verify you are human",
            "page not found",
            "error occurred"
        ]

        texto_minusculo = texto.lower()

        if any(
            mensagem in texto_minusculo
            for mensagem in mensagens_erro
        ):
            return ""

        return texto

    except Exception as erro:

        print(
            f"Erro ao coletar {url}: {erro}"
        )

        return ""
