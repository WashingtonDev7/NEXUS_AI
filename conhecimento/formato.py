import json
import re
from pathlib import Path


class GerenciadorFormato:

    def __init__(self):

        arquivo = (
            Path(__file__).resolve().parent
            / "resolucoes.json"
        )

        if arquivo.exists():

            with open(
                arquivo,
                "r",
                encoding="utf-8-sig"
            ) as f:

                self.dados = json.load(f)

        else:

            self.dados = {}

    # =========================================================
    # DETECTAR FORMATO
    # =========================================================

    def detectar(self, texto: str):

        texto = texto.lower()

        # -----------------------------------------------------
        # DESTINOS / PLATAFORMAS
        # -----------------------------------------------------

        formatos = {

            # Vídeo curto / celular
            "tiktok": "9:16",
            "tik tok": "9:16",
            "stories": "9:16",
            "story": "9:16",
            "facebook stories": "9:16",
            "instagram stories": "9:16",
            "instagram reels": "9:16",
            "reels": "9:16",
            "shorts": "9:16",
            "youtube shorts": "9:16",

            # Instagram
            "instagram retrato": "4:5",
            "instagram portrait": "4:5",
            "post vertical": "4:5",

            # Paisagem
            "youtube": "16:9",
            "youtube video": "16:9",
            "facebook capa": "16:9",
            "facebook cover": "16:9",

            # Ultrawide
            "ultrawide": "21:9",
            "wide screen": "21:9",
            "cinema": "2.39:1",
            "cinematografico": "2.39:1",

            # Quadrado
            "quadrado": "1:1",
            "square": "1:1",

            # Retrato
            "retrato": "4:5",
            "portrait": "4:5",

            # Paisagem
            "paisagem": "16:9",
            "horizontal": "16:9",

            # Vertical genérico
            "vertical": "9:16",
            "celular": "9:16",
            "mobile": "9:16",
        }

        # -----------------------------------------------------
        # PROPORÇÃO EXPLÍCITA
        # -----------------------------------------------------

        encontrados = re.findall(
            r"\b(9:16|16:9|1:1|4:5|5:4|4:3|3:4|3:2|2:3|21:9|2\.39:1)\b",
            texto
        )

        if encontrados:

            return encontrados[0]

        # -----------------------------------------------------
        # PLATAFORMA
        # -----------------------------------------------------

        for palavra, proporcao in formatos.items():

            if palavra in texto:

                return proporcao

        # -----------------------------------------------------
        # PADRÃO NEXUS
        # -----------------------------------------------------

        return "16:9"

    # =========================================================
    # RESOLUÇÃO
    # =========================================================

    def resolucao(self, proporcao: str, qualidade="4K"):

        qualidade = qualidade.lower()

        # -----------------------------------------------------
        # 4K
        # -----------------------------------------------------

        if qualidade in ("4k", "uhd"):

            tabela = {

                "16:9": (3840, 2160),

                "9:16": (2160, 3840),

                "1:1": (4096, 4096),

                "4:5": (3277, 4096),

                "5:4": (4096, 3277),

                "4:3": (4096, 3072),

                "3:4": (3072, 4096),

                "3:2": (4096, 2731),

                "2:3": (2731, 4096),

                "21:9": (4096, 1755),

                "2.39:1": (4096, 1714),
            }

            return tabela.get(
                proporcao,
                (3840, 2160)
            )

        # -----------------------------------------------------
        # 2K / QHD
        # -----------------------------------------------------

        if qualidade in ("2k", "qhd"):

            tabela = {

                "16:9": (2560, 1440),

                "9:16": (1440, 2560),

                "1:1": (2048, 2048),

                "4:5": (1638, 2048),

                "5:4": (2048, 1638),

                "4:3": (2048, 1536),

                "3:4": (1536, 2048),

                "3:2": (2048, 1365),

                "2:3": (1365, 2048),

            }

            return tabela.get(
                proporcao,
                (2560, 1440)
            )

        # -----------------------------------------------------
        # 1080P
        # -----------------------------------------------------

        if qualidade in (
            "1080p",
            "full hd",
            "fhd"
        ):

            tabela = {

                "16:9": (1920, 1080),

                "9:16": (1080, 1920),

                "1:1": (1080, 1080),

                "4:5": (1080, 1350),

                "5:4": (1350, 1080),

                "4:3": (1440, 1080),

                "3:4": (1080, 1440),

                "3:2": (1620, 1080),

                "2:3": (1080, 1620),
            }

            return tabela.get(
                proporcao,
                (1920, 1080)
            )

        return (3840, 2160)

    # =========================================================
    # LIMPAR DESTINO DO PROMPT
    # =========================================================

    def limpar_prompt(self, texto: str):

        remover = [

            "para tiktok",
            "pro tiktok",
            "para o tiktok",
            "no tiktok",

            "para tik tok",
            "pro tik tok",

            "para instagram",
            "pro instagram",

            "para reels",
            "pro reels",

            "para stories",
            "pro stories",

            "para facebook stories",
            "pro facebook stories",

            "para youtube shorts",
            "pro youtube shorts",

            "para shorts",
        ]

        resultado = texto

        for termo in remover:

            resultado = re.sub(
                re.escape(termo),
                "",
                resultado,
                flags=re.IGNORECASE
            )

        return re.sub(
            r"\s+",
            " ",
            resultado
        ).strip()
