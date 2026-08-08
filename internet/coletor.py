import requests
from bs4 import BeautifulSoup


def coletar(url):

    try:

        resposta = requests.get(
            url,
            timeout=10,
            headers={
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) NEXUS_AI/1.0"
            }
        )

        resposta.raise_for_status()

        pagina = BeautifulSoup(
            resposta.text,
            "html.parser"
        )

        # Remove elementos que normalmente
        # não fazem parte da notícia.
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

        # Remove elementos relacionados a publicidade,
        # assinatura e navegação.
        palavras_irrelevantes = [
            "advert",
            "ads",
            "publicidade",
            "pub",
            "banner",
            "newsletter",
            "assinatura",
            "subscribe",
            "subscription",
            "cookie",
            "cookies",
            "menu",
            "social",
            "share"
        ]

        for elemento in pagina.find_all(
            ["div", "section", "aside"]
        ):

            classes = " ".join(
                elemento.get("class", [])
            ).lower()

            identificador = (
                elemento.get("id", "")
                .lower()
            )

            texto_identificador = (
                classes + " " + identificador
            )

            if any(
                palavra in texto_identificador
                for palavra in palavras_irrelevantes
            ):
                elemento.decompose()

        # Procura primeiro o conteúdo principal.
        principal = (
            pagina.find("article")
            or pagina.find("main")
        )

        if principal:

            titulo = principal.find("h1")

            texto = principal.get_text(
                separator=" ",
                strip=True
            )

            if titulo:

                titulo_texto = titulo.get_text(
                    " ",
                    strip=True
                )

                if titulo_texto not in texto:

                    texto = (
                        titulo_texto
                        + " "
                        + texto
                    )

        else:

            titulo = pagina.find("h1")

            texto = pagina.get_text(
                separator=" ",
                strip=True
            )

            if titulo:

                titulo_texto = titulo.get_text(
                    " ",
                    strip=True
                )

                if titulo_texto not in texto:

                    texto = (
                        titulo_texto
                        + " "
                        + texto
                    )

        # Remove espaços duplicados.
        texto = " ".join(texto.split())

        # Rejeita páginas que claramente não
        # possuem conteúdo útil.
        if len(texto) < 200:
            return ""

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

        return ""