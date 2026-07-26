import sqlite3

def criar_banco():
    conexao = sqlite3.connect("memoria/nexus.db")
    cursor = conexao.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS memoria (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pergunta TEXT,
        resposta TEXT
    )
    """)

    conexao.commit()
    conexao.close()


def salvar(pergunta, resposta):
    conexao = sqlite3.connect("memoria/nexus.db")
    cursor = conexao.cursor()

    cursor.execute(
        "INSERT INTO memoria (pergunta, resposta) VALUES (?, ?)",
        (pergunta, resposta)
    )

    conexao.commit()
    conexao.close()


def lembrar(pergunta):
    conexao = sqlite3.connect("memoria/nexus.db")
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT resposta FROM memoria WHERE pergunta = ?",
        (pergunta,)
    )

    resultado = cursor.fetchone()

    conexao.close()

    if resultado:
        return resultado[0]
    else:
        return "Não encontrei essa informação."


criar_banco()

print("Memória da NEXUS_AI pronta!")