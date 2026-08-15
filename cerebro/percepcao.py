"""
Módulo de Percepção da NEXUS.
Responsável por limpar, normalizar e extrair sinais básicos da entrada do usuário.
"""

import re
from typing import Dict, List


def limpar_texto(texto: str) -> str:
    if not texto:
        return ""
    texto = texto.strip()
    texto = re.sub(r"\s+", " ", texto)
    return texto


def extrair_entidades_simples(texto: str) -> Dict[str, List[str]]:
    """Extração leve de entidades (sem NLP pesado)."""
    texto_lower = texto.lower()

    entidades = {
        "nomes": [],
        "tecnologias": [],
        "acoes": [],
    }

    techs = [
        "python", "javascript", "java", "linux", "windows", "docker",
        "git", "github", "sql", "sqlite", "ollama", "llama", "ia",
        "inteligência artificial", "machine learning", "api"
    ]
    for t in techs:
        if t in texto_lower:
            entidades["tecnologias"].append(t)

    acoes = [
        "pesquisar", "buscar", "procurar", "explicar", "resumir",
        "guardar", "lembrar", "analisar", "comparar", "criar",
        "escrever", "gerar", "listar", "mostrar"
    ]
    for a in acoes:
        if a in texto_lower:
            entidades["acoes"].append(a)

    match = re.search(
        r"(?:meu nome é|me chamo|eu sou)\s+([A-Za-zÀ-ú]+)",
        texto,
        re.IGNORECASE
    )
    if match:
        entidades["nomes"].append(match.group(1).strip())

    return entidades


def perceber(mensagem: str) -> dict:
    """
    Ponto de entrada da percepção.
    Retorna um dicionário com texto limpo + sinais extraídos.
    """
    limpo = limpar_texto(mensagem)
    entidades = extrair_entidades_simples(limpo)

    return {
        "texto_original": mensagem,
        "texto_limpo": limpo,
        "entidades": entidades,
        "tamanho": len(limpo),
        "tem_pergunta": "?" in mensagem or any(
            p in limpo.lower()
            for p in ["o que", "quem", "como", "quando", "onde", "por que", "qual"]
        ),
    }
