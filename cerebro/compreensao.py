"""
Módulo de Compreensão da NEXUS_AI.

Responsável por:
- normalizar erros comuns de digitação;
- identificar a intenção do usuário;
- detectar pedidos de imagem e vídeo;
- definir o objetivo da solicitação.
"""

from typing import Tuple
import re
import unicodedata


# ============================================================
# NORMALIZAÇÃO
# ============================================================

CORRECOES = {
    "fasa": "faca",
    "fassa": "faca",
    "fas": "faz",
    "imagen": "imagem",
    "imajen": "imagem",
    "imagens": "imagem",
    "fot": "foto",
    "robos": "robo",
    "paradisiaca": "paradisiaca",
}


def remover_acentos(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto)

    return "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )


def normalizar_texto(texto: str) -> str:
    """
    Normaliza:
    - letras minÃºsculas;
    - acentos;
    - erros comuns;
    - espaÃ§os duplicados.
    """

    texto = texto.lower().strip()

    texto = remover_acentos(texto)

    palavras = texto.split()

    palavras_corrigidas = []

    for palavra in palavras:
        palavra = CORRECOES.get(palavra, palavra)
        palavras_corrigidas.append(palavra)

    texto = " ".join(palavras_corrigidas)

    texto = re.sub(r"\s+", " ", texto)

    return texto.strip()


# ============================================================
# INTENÇÕES
# ============================================================

INTENCOES = {

    "memoria_guardar": [
        "guarde",
        "guarda",
        "salvar",
        "salva",
        "lembre",
        "lembrar",
        "anote",
        "anotar",
        "meu nome e",
        "me chamo",
        "eu sou",
    ],

    "memoria_buscar": [
        "o que voce lembra",
        "qual meu nome",
        "qual e meu nome",
        "quem sou eu",
        "quem eu sou",
        "voce sabe meu nome",
        "voce lembra",
        "lembra de",
        "o que eu te falei",
        "minha informacao",
    ],

    "pesquisa": [
        "pesquisar",
        "pesquise",
        "pesquisa",
        "buscar",
        "busque",
        "o que e",
        "quem e",
        "como funciona",
        "qual e",
        "versao",
        "hoje",
        "atualmente",
        "noticia",
        "noticias",
        "ultimas",
    ],

    "codigo": [
        "codigo",
        "programar",
        "python",
        "javascript",
        "erro",
        "bug",
        "funcao",
        "script",
        "implementar",
        "escreva um codigo",
    ],

    "resumo": [
        "resuma",
        "resumir",
        "resumo",
        "faca um resumo",
    ],

    "analise": [
        "analise",
        "analisar",
        "compare",
        "comparar",
        "explique",
        "explica",
        "diferenca entre",
    ],

    "video": [
        "video",
        "filme",
        "filmar",
        "clipe",
        "gravacao",
        "animacao",
    ],

    "imagem": [
        "imagem",
        "foto",
        "fotografia",
        "desenho",
        "arte",
        "ilustracao",
        "render",
        "renderizacao",
    ],

    "conversa": [
        "ola",
        "oi",
        "tudo bem",
        "como voce esta",
        "quem e voce",
        "o que voce faz",
        "ajuda",
        "obrigado",
        "valeu",
    ],
}


# ============================================================
# DETECÇÃO DE IMAGEM
# ============================================================

VERBOS_IMAGEM = [
    "faz",
    "faca",
    "fazer",
    "cria",
    "crie",
    "criar",
    "gera",
    "gere",
    "gerar",
    "desenha",
    "desenhe",
    "desenhar",
    "produza",
    "produzir",
]


SUBSTANTIVOS_IMAGEM = [
    "imagem",
    "foto",
    "fotografia",
    "desenho",
    "arte",
    "ilustracao",
    "render",
]


def detectar_imagem(texto: str) -> bool:
    """
    Detecta pedidos de geração de imagem.

    Exemplos:

    crie uma imagem
    crie uma mulher
    crie um gato
    gere um alien
    faça um robô
    desenhe um guerreiro
    cria uma cidade futurista
    """

    texto = normalizar_texto(texto)

    palavras = texto.split()

    tem_verbo = any(
        verbo in palavras
        for verbo in VERBOS_IMAGEM
    )

    tem_substantivo = any(
        palavra in palavras
        for palavra in SUBSTANTIVOS_IMAGEM
    )

    # --------------------------------------------------------
    # Caso explícito:
    # "crie uma imagem"
    # "faça uma foto"
    # --------------------------------------------------------

    if tem_verbo and tem_substantivo:
        return True

    # --------------------------------------------------------
    # Pedidos naturais:
    #
    # "crie uma mulher"
    # "crie um gato"
    # "gere um alien"
    # "faça um robô"
    #
    # Se houver verbo de criação e não for uma pergunta,
    # tratamos como geração de imagem.
    # --------------------------------------------------------

    if tem_verbo:

        indicadores_conversa = [
            "como",
            "porque",
            "por que",
            "o que",
            "quem",
            "quando",
            "onde",
            "qual",
        ]

        if not any(
            indicador in palavras
            for indicador in indicadores_conversa
        ):
            return True

    return False


# ============================================================
# CLASSIFICADOR
# ============================================================

def classificar_intencao(texto: str) -> str:

    texto_lower = normalizar_texto(texto)

    # ========================================================
    # 1. VIDEO EXPLICITO
    # ========================================================
    #
    # Só classifica como vídeo quando o usuário realmente
    # pede vídeo, filme, clipe ou animação.
    #
    # Palavras como "cinematográfico", "aparência de filme"
    # ou "estilo de filme" NÃO significam vídeo.
    #

    pedidos_video = [
        "crie um video",
        "criar um video",
        "cria um video",
        "faca um video",
        "fazer um video",
        "faz um video",
        "gere um video",
        "gerar um video",
        "gera um video",

        "crie uma animacao",
        "criar uma animacao",
        "cria uma animacao",
        "faca uma animacao",
        "fazer uma animacao",
        "faz uma animacao",

        "crie um clipe",
        "criar um clipe",
        "cria um clipe",
        "faca um clipe",
        "fazer um clipe",
        "faz um clipe",

        "crie um filme",
        "criar um filme",
        "cria um filme",
        "faca um filme",
        "fazer um filme",
        "faz um filme",
    ]

    if any(
        pedido in texto_lower
        for pedido in pedidos_video
    ):
        return "video"

    # ========================================================
    # 2. IMAGEM EXPLICITA
    # ========================================================

    pedidos_imagem = [
        "crie uma imagem",
        "criar uma imagem",
        "cria uma imagem",
        "faca uma imagem",
        "fazer uma imagem",
        "faz uma imagem",
        "gere uma imagem",
        "gerar uma imagem",
        "gera uma imagem",

        "crie uma foto",
        "criar uma foto",
        "cria uma foto",
        "faca uma foto",
        "fazer uma foto",
        "faz uma foto",
        "gere uma foto",
        "gerar uma foto",
        "gera uma foto",

        "crie uma fotografia",
        "criar uma fotografia",
        "cria uma fotografia",
        "faca uma fotografia",
        "fazer uma fotografia",
        "gere uma fotografia",
        "gerar uma fotografia",

        "crie um desenho",
        "cria um desenho",
        "criar um desenho",
        "faca um desenho",
        "fazer um desenho",
        "gere um desenho",
        "gerar um desenho",

        "desenhe uma imagem",
        "desenhar uma imagem",
    ]

    if any(
        pedido in texto_lower
        for pedido in pedidos_imagem
    ):
        return "imagem"

    # ========================================================
    # 3. IMAGEM NATURAL
    # ========================================================

    if detectar_imagem(texto_lower):
        return "imagem"

    # ========================================================
    # 4. IMAGEM COM REFERENCIA PESSOAL
    # ========================================================

    palavras_imagem = [
        "imagem",
        "foto",
        "fotografia",
        "desenho",
    ]

    referencias_pessoais = [
        "minha",
        "meu",
        "mim",
        "eu",
        "me",
    ]

    if (
        any(
            p in texto_lower
            for p in palavras_imagem
        )
        and
        any(
            p in texto_lower
            for p in referencias_pessoais
        )
    ):
        return "imagem"

    # ========================================================
    # 5. ACOES VISUAIS
    # ========================================================

    acoes_visuais = [
        "crie eu",
        "cria eu",
        "criar eu",
        "faca eu",
        "faz eu",
        "fazer eu",
        "gere eu",
        "gera eu",
        "gerar eu",

        "me transforme",
        "me transforma",
        "me transformar",

        "me coloque",
        "me coloca",
        "me colocar",

        "me faca",
        "me faz",
        "me fazer",

        "quero eu",
        "quero me",

        "coloque eu",
        "coloca eu",
    ]

    elementos_visuais = [
        "guerreiro",
        "guerreira",
        "robo",
        "armadura",
        "super saiyajin",
        "saiyajin",
        "super saiyan",
        "praia",
        "cidade",
        "futurista",
        "cyberpunk",
        "alienigena",
        "alien",
        "heroi",
        "vilao",
        "personagem",
        "dragao",
        "espacial",
        "galaxia",
        "fantasia",
    ]

    referencias_fantasia = [
        "goku",
        "dragon ball",
        "dragonball",
        "saiyajin",
        "saiyan",
        "saijin",
        "super saiyajin",
        "super saiyan",
        "super saijin",
        "super sayajin",
        "anime",
        "manga",
    ]

    referencias_transformacao = [
        "cabelo",
        "olhos",
        "rosto",
        "roupa",
        "roupas",
        "armadura",
        "corpo",
        "transformar",
        "transforme",
        "transforma",
        "personagem",
    ]

    if any(
        p in texto_lower
        for p in acoes_visuais
    ):

        if (
            any(
                p in texto_lower
                for p in elementos_visuais
            )
            or
            any(
                p in texto_lower
                for p in referencias_fantasia
            )
            or
            any(
                p in texto_lower
                for p in referencias_transformacao
            )
        ):
            return "imagem"

    # ========================================================
    # 6. DEMAIS INTENCOES
    # ========================================================

    for intencao, palavras in INTENCOES.items():

        if any(
            p in texto_lower
            for p in palavras
        ):
            return intencao

    # ========================================================
    # 7. PERGUNTAS
    # ========================================================

    if "?" in texto:
        return "pesquisa"

    return "conversa"

def definir_objetivo(
    texto: str,
    intencao: str
) -> str:

    mapa = {

        "memoria_guardar":
            "Armazenar informaÃ§Ã£o na memÃ³ria de longo prazo",

        "memoria_buscar":
            "Recuperar informaÃ§Ã£o da memÃ³ria",

        "pesquisa":
            "Buscar informaÃ§Ãµes atualizadas na internet e responder",

        "video":
            "Gerar um vídeo atravÃ©s do provedor de vídeo",

        "imagem":
            "Gerar uma imagem atravÃ©s do provedor de imagens",

        "codigo":
            "Ajudar com programaÃ§Ã£o e cÃ³digo",

        "resumo":
            "Gerar um resumo claro do conteÃºdo",

        "analise":
            "Analisar e explicar o assunto com profundidade",

        "conversa":
            "Manter uma conversa Ãºtil e natural",
    }

    return mapa.get(
        intencao,
        "Entender e responder Ã  solicitação do usuário"
    )


# ============================================================
# API PRINCIPAL
# ============================================================

def compreender(
    texto: str
) -> Tuple[str, str]:

    intencao = classificar_intencao(texto)

    objetivo = definir_objetivo(
        texto,
        intencao
    )

    return intencao, objetivo

