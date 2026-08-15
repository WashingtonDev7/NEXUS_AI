"""
Sistema de conhecimento local da NEXUS.
"""

import os

BASE = os.path.dirname(__file__)


def listar_notas() -> list:
    pasta = os.path.join(BASE, "notas")
    if not os.path.exists(pasta):
        return []
    return [f for f in os.listdir(pasta) if f.endswith(".txt")]


def ler_nota(nome: str) -> str:
    caminho = os.path.join(BASE, "notas", nome)
    if not os.path.exists(caminho):
        return "Nota não encontrada."
    with open(caminho, "r", encoding="utf-8") as f:
        return f.read()
