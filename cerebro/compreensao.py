"""
Módulo de Compreensão da NEXUS_AI.

Responsável por:
- normalizar erros comuns de digitação;
- identificar a intenção do usuário;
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
    - letras minúsculas;
    - acentos;
    - erros comuns;
    - espaços duplicados.
    """

    texto = texto.lower().strip()

    # Remove acentos:
    texto = remover_acentos(texto)

    # Corrige palavras conhecidas:
    palavras = texto.split()

    palavras_corrigidas = []

    for palavra in palavras:
        palavra = CORRECOES.get(palavra, palavra)
        palavras_corrigidas.append(palavra)

    texto = " ".join(palavras_corrigidas)

    # Espaços duplicados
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
        "vídeo",
        "filme",
        "filmar",
        "clipe",
        "gravação",
        "gravacao",
        "animacao",
        "animação",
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

    Exemplos reconhecidos:

    "faz uma imagem..."
    "faca uma imagem..."
    "cria uma foto..."
    "gera uma arte..."
    "desenha um robo..."
    "fasa eu em uma praia..."
    """

    palavras = texto.split()

    tem_verbo = any(
        verbo in palavras
        for verbo in VERBOS_IMAGEM
    )

    tem_substantivo = any(
        palavra in palavras
        for palavra in SUBSTANTIVOS_IMAGEM
    )

    # Caso explícito:
    if tem_verbo and tem_substantivo:
        return True

    # Frases como:
    # "desenha um robo"
    # "cria um robo"
    # "faz eu numa praia"
    #
    # Quando o usuário usa um verbo de criação,
    # assumimos imagem se não houver sinal claro
    # de pergunta/conversa.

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
            palavra in texto
            for palavra in indicadores_conversa
        ):
            return True

    return False


# ============================================================
# CLASSIFICADOR
# ============================================================

def classificar_intencao(texto: str) -> str:
    texto_lower = texto.lower().strip()

    # --------------------------------------------------------------
    # VÍDEO
    # Deve ser detectado ANTES de imagem.
    # Assim frases como:
    # "crie um vídeo meu na praia"
    # "faça um filme comigo"
    # não serão confundidas com geração de imagem.
    # --------------------------------------------------------------

    palavras_video = [
        "video",
        "vídeo",
        "filme",
        "filmar",
        "clipe",
        "gravacao",
        "gravação",
        "animacao",
        "animação",
    ]

    if any(p in texto_lower for p in palavras_video):
        return "video"

    # --------------------------------------------------------------
    # IMAGEM
    # Detecta pedidos explícitos e também frases naturais como:
    # "uma imagem minha na praia"
    # "uma foto de mim com robôs"
    # "imagem minha em uma cidade futurista"
    # --------------------------------------------------------------

    palavras_imagem = [
        "imagem", "foto", "fotografia", "desenho"
    ]

    referencias_pessoais = [
        "minha", "meu", "mim", "eu", "me"
    ]

    if (
        any(p in texto_lower for p in palavras_imagem)
        and any(p in texto_lower for p in referencias_pessoais)
    ):
        return "imagem"

    # Pedidos gerais de geração de imagem
    pedidos_imagem = [
        "crie uma imagem",
        "criar uma imagem",
        "cria uma imagem",
        "faça uma imagem",
        "fazer uma imagem",
        "faz uma imagem",
        "gere uma imagem",
        "gerar uma imagem",
        "gera uma imagem",
        "crie uma foto",
        "criar uma foto",
        "cria uma foto",
        "faça uma foto",
        "fazer uma foto",
        "faz uma foto",
        "gere uma foto",
        "gerar uma foto",
        "gera uma foto",
        "crie uma fotografia",
        "faça uma fotografia",
        "gere uma fotografia",
        "desenhe uma imagem",
        "desenhar uma imagem",
        "faça um desenho",
        "crie um desenho"
    ]

    if any(p in texto_lower for p in pedidos_imagem):
        return "imagem"

    # --------------------------------------------------------------
    # AÇÕES VISUAIS
    # Permite frases naturais como:
    # "crie eu como guerreiro"
    # "me transforma em robô"
    # "me coloca na praia"
    # "quero eu como super saiyajin"
    # --------------------------------------------------------------

    acoes_visuais = [
        "crie eu",
        "cria eu",
        "criar eu",
        "faça eu",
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
        "me faça",
        "me faz",
        "me fazer",

        "quero eu",
        "quero me",
        "coloque eu",
        "coloca eu"
    ]

    elementos_visuais = [
        "guerreiro",
        "guerreira",
        "robô",
        "robo",
        "armadura",
        "super saiyajin",
        "saiyajin",
        "super saiyan",
        "praia",
        "cidade",
        "futurista",
        "cyberpunk",
        "alienígena",
        "alien",
        "herói",
        "heroi",
        "vilão",
        "vilao",
        "personagem",
        "dragão",
        "dragao",
        "espacial",
        "galáxia",
        "galaxia",
        "fantasia"
    ]

    # Também reconhece referências visuais mesmo quando
    # o usuário escreve com pequenas variações ou erros.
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
        "manga"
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
        "personagem"
    ]

    if any(p in texto_lower for p in acoes_visuais):
        if (
            any(p in texto_lower for p in elementos_visuais)
            or any(p in texto_lower for p in referencias_fantasia)
            or any(p in texto_lower for p in referencias_transformacao)
        ):
            return "imagem"


    # --------------------------------------------------------------
    # Demais intenções
    # --------------------------------------------------------------

    for intencao, palavras in INTENCOES.items():
        if any(p in texto_lower for p in palavras):
            return intencao

    if "?" in texto:
        return "pesquisa"

    return "conversa"


def definir_objetivo(
    texto: str,
    intencao: str
) -> str:

    mapa = {

        "memoria_guardar":
            "Armazenar informação na memória de longo prazo",

        "memoria_buscar":
            "Recuperar informação da memória",

        "pesquisa":
            "Buscar informações atualizadas na internet e responder",

        "video":
            "Gerar um vídeo através do provedor de vídeo",

        "imagem":
            "Gerar uma imagem através do provedor de imagens",

        "codigo":
            "Ajudar com programação e código",

        "resumo":
            "Gerar um resumo claro do conteúdo",

        "analise":
            "Analisar e explicar o assunto com profundidade",

        "conversa":
            "Manter uma conversa útil e natural",
    }

    return mapa.get(
        intencao,
        "Entender e responder à solicitação do usuário"
    )


# ============================================================
# API PRINCIPAL
# ============================================================

def compreender(texto: str) -> Tuple[str, str]:

    intencao = classificar_intencao(texto)

    objetivo = definir_objetivo(
        texto,
        intencao
    )

    return intencao, objetivo
