"""
Módulo de Percepção da NEXUS.
Responsável por limpar, normalizar e extrair sinais básicos da entrada do usuário.
"""

import re
import sys
from typing import Dict, List


# ============================================================
# ENELVO
# ============================================================

BASE_DIR = r"F:\NEXUS\NEXUS_AI"
ENELVO_DIR = r"F:\NEXUS\NEXUS_AI\infra\enelvo"

if ENELVO_DIR not in sys.path:
    sys.path.insert(0, ENELVO_DIR)

try:
    from enelvo.normaliser import Normaliser

    _normalizador_enelvo = Normaliser()
    ENELVO_DISPONIVEL = True

except Exception as erro:
    _normalizador_enelvo = None
    ENELVO_DISPONIVEL = False
    print(f"[NEXUS] Aviso: Enelvo indisponível: {erro}")


# ============================================================
# CORREÇÕES ESPECÍFICAS DA NEXUS
# ============================================================

CORRECOES_NEXUS = {
    "informasses": "informações",
}


def normalizar_com_enelvo(texto: str) -> str:
    """
    Normaliza erros informais de digitação usando o Enelvo.

    O Enelvo é usado como primeira camada de correção.
    Correções específicas da NEXUS são aplicadas depois
    para evitar correções lexicais inadequadas.
    """

    if not texto:
        return ""

    if not ENELVO_DISPONIVEL:
        return texto

    try:
        texto_normalizado = _normalizador_enelvo.normalise(texto)

    except Exception as erro:
        print(f"[NEXUS] Aviso: falha no Enelvo: {erro}")
        return texto

    palavras = texto_normalizado.split()

    palavras_corrigidas = [
        CORRECOES_NEXUS.get(palavra.lower(), palavra)
        for palavra in palavras
    ]

    return " ".join(palavras_corrigidas)


# ============================================================
# LIMPEZA
# ============================================================

def limpar_texto(texto: str) -> str:
    if not texto:
        return ""

    texto = texto.strip()
    texto = re.sub(r"\s+", " ", texto)

    return texto


# ============================================================
# ENTIDADES
# ============================================================

def extrair_entidades_simples(texto: str) -> Dict[str, List[str]]:
    """Extração leve de entidades (sem NLP pesado)."""

    texto_lower = texto.lower()

    entidades = {
        "nomes": [],
        "tecnologias": [],
        "acoes": [],
    }

    techs = [
        "python",
        "javascript",
        "java",
        "linux",
        "windows",
        "docker",
        "git",
        "github",
        "sql",
        "sqlite",
        "ollama",
        "llama",
        "ia",
        "inteligência artificial",
        "machine learning",
        "api",
    ]

    for t in techs:
        if t in texto_lower:
            entidades["tecnologias"].append(t)

    acoes = [
        "pesquisar",
        "buscar",
        "procurar",
        "explicar",
        "resumir",
        "guardar",
        "lembrar",
        "analisar",
        "comparar",
        "criar",
        "escrever",
        "gerar",
        "listar",
        "mostrar",
    ]

    for a in acoes:
        if a in texto_lower:
            entidades["acoes"].append(a)

    match = re.search(
        r"(?:meu nome é|me chamo|eu sou)\s+([A-Za-zÀ-ú]+)",
        texto,
        re.IGNORECASE,
    )

    if match:
        entidades["nomes"].append(
            match.group(1).strip()
        )

    return entidades


# ============================================================
# PERCEPÇÃO
# ============================================================

def perceber(mensagem: str) -> dict:
    """
    Ponto de entrada da percepção.

    Fluxo:

    mensagem original
        ↓
    limpeza
        ↓
    normalização informal com Enelvo
        ↓
    correções específicas da NEXUS
        ↓
    extração de entidades
    """

    limpo = limpar_texto(mensagem)

    texto_normalizado = normalizar_com_enelvo(
        limpo
    )

    entidades = extrair_entidades_simples(
        texto_normalizado
    )

    return {
        "texto_original": mensagem,

        "texto_limpo": texto_normalizado,

        "texto_normalizado": texto_normalizado,

        "entidades": entidades,

        "tamanho": len(texto_normalizado),

        "tem_pergunta": "?" in mensagem or any(
            p in texto_normalizado.lower()
            for p in [
                "o que",
                "quem",
                "como",
                "quando",
                "onde",
                "por que",
                "qual",
            ]
        ),

        "enelvo": ENELVO_DISPONIVEL,
    }
