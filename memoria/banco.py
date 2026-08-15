"""
Banco de dados SQLite da memória da NEXUS.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "nexus.db")


def _conectar():
    return sqlite3.connect(DB_PATH)


def criar_banco():
    conexao = _conectar()
    cursor = conexao.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS memoria (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chave TEXT NOT NULL,
        valor TEXT NOT NULL,
        criado_em TEXT,
        atualizado_em TEXT
    )
    """)

    # Índice para busca mais rápida
    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_memoria_chave ON memoria(chave)
    """)

    conexao.commit()
    conexao.close()


def salvar(chave: str, valor: str):
    conexao = _conectar()
    cursor = conexao.cursor()
    agora = datetime.now().isoformat()

    # Atualiza se já existir a mesma chave
    cursor.execute("SELECT id FROM memoria WHERE chave = ?", (chave,))
    existe = cursor.fetchone()

    if existe:
        cursor.execute(
            "UPDATE memoria SET valor = ?, atualizado_em = ? WHERE chave = ?",
            (valor, agora, chave)
        )
    else:
        cursor.execute(
            "INSERT INTO memoria (chave, valor, criado_em, atualizado_em) VALUES (?, ?, ?, ?)",
            (chave, valor, agora, agora)
        )

    conexao.commit()
    conexao.close()


def lembrar_exato(chave: str) -> str | None:
    conexao = _conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT valor FROM memoria WHERE chave = ?", (chave,))
    resultado = cursor.fetchone()
    conexao.close()
    return resultado[0] if resultado else None


def listar_tudo(limit: int = 50):
    conexao = _conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "SELECT chave, valor, atualizado_em FROM memoria ORDER BY id DESC LIMIT ?",
        (limit,)
    )
    resultados = cursor.fetchall()
    conexao.close()
    return resultados


def buscar_por_palavras(texto: str, limit: int = 5):
    """Busca por palavras-chave (simples, sem embeddings)."""
    palavras = [p.lower() for p in texto.split() if len(p) > 2]
    if not palavras:
        return []

    conexao = _conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT chave, valor FROM memoria")
    todos = cursor.fetchall()
    conexao.close()

    pontuados = []
    for chave, valor in todos:
        texto_mem = (chave + " " + valor).lower()
        score = sum(1 for p in palavras if p in texto_mem)
        if score > 0:
            pontuados.append((score, chave, valor))

    pontuados.sort(key=lambda x: x[0], reverse=True)
    return [(c, v) for _, c, v in pontuados[:limit]]


# Inicializa o banco ao importar
criar_banco()
print("Memória da NEXUS_AI pronta!")
