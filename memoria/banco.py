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

    # Verifica se a tabela antiga existe (com coluna "pergunta")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='memoria'")
    existe = cursor.fetchone()

    if existe:
        cursor.execute("PRAGMA table_info(memoria)")
        colunas = [col[1] for col in cursor.fetchall()]

        # Se for a estrutura antiga, migra
        if "pergunta" in colunas and "chave" not in colunas:
            print("Migrando banco de memória antigo...")
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS memoria_nova (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chave TEXT NOT NULL,
                valor TEXT NOT NULL,
                criado_em TEXT,
                atualizado_em TEXT
            )
            """)
            cursor.execute("""
            INSERT INTO memoria_nova (chave, valor, criado_em, atualizado_em)
            SELECT pergunta, resposta, datetime('now'), datetime('now') FROM memoria
            """)
            cursor.execute("DROP TABLE memoria")
            cursor.execute("ALTER TABLE memoria_nova RENAME TO memoria")
            print("Migração concluída.")

    # Garante a estrutura nova
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS memoria (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chave TEXT NOT NULL,
        valor TEXT NOT NULL,
        criado_em TEXT,
        atualizado_em TEXT
    )
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_memoria_chave ON memoria(chave)
    """)

    conexao.commit()
    conexao.close()


def salvar(chave: str, valor: str):
    conexao = _conectar()
    cursor = conexao.cursor()
    agora = datetime.now().isoformat()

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


def lembrar_exato(chave: str):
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


criar_banco()
print("Memória da NEXUS_AI pronta!")


def buscar_todos_conhecimentos():
    """
    Retorna todos os conhecimentos semânticos armazenados.
    """
    conexao = _conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            entidade,
            relacao,
            valor,
            contexto,
            origem,
            embedding
        FROM conhecimento
        ORDER BY id ASC
    """)

    resultados = cursor.fetchall()

    conexao.close()

    return resultados
