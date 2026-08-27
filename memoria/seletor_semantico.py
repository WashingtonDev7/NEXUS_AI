"""
Seletor semântico da NEXUS_AI.
"""

from pathlib import Path
import sqlite3


RAIZ = Path(__file__).resolve().parent
BANCO = RAIZ / "nexus.db"


def _conectar():
    return sqlite3.connect(BANCO)


def _inicializar():
    with _conectar() as conexao:
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS conhecimento (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entidade TEXT NOT NULL,
                relacao TEXT NOT NULL,
                valor TEXT NOT NULL,
                contexto TEXT DEFAULT '',
                origem TEXT DEFAULT 'memoria'
            )
            """
        )
        conexao.commit()


_inicializar()


def adicionar_conhecimento(
    entidade: str,
    relacao: str,
    valor: str,
    contexto: str = "",
    origem: str = "memoria"
):
    _inicializar()

    with _conectar() as conexao:
        conexao.execute(
            """
            INSERT INTO conhecimento
            (
                entidade,
                relacao,
                valor,
                contexto,
                origem
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                entidade,
                relacao,
                valor,
                contexto,
                origem
            )
        )
        conexao.commit()


def selecionar_conhecimento(
    pergunta: str,
    limite: int = 5
):
    _inicializar()

    pergunta = pergunta.strip().lower()

    if not pergunta:
        return []

    palavras = [
        palavra
        for palavra in pergunta.split()
        if len(palavra) >= 3
    ]

    if not palavras:
        return []

    resultados = []

    with _conectar() as conexao:

        for palavra in palavras:

            termo = f"%{palavra}%"

            encontrados = conexao.execute(
                """
                SELECT
                    entidade,
                    relacao,
                    valor,
                    contexto,
                    origem
                FROM conhecimento
                WHERE
                    LOWER(entidade) LIKE ?
                    OR LOWER(relacao) LIKE ?
                    OR LOWER(valor) LIKE ?
                    OR LOWER(contexto) LIKE ?
                LIMIT ?
                """,
                (
                    termo,
                    termo,
                    termo,
                    termo,
                    limite
                )
            ).fetchall()

            for item in encontrados:

                if item not in resultados:
                    resultados.append(item)

                if len(resultados) >= limite:
                    return resultados[:limite]

    return resultados[:limite]