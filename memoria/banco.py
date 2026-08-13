import sqlite3

CAMINHO_BANCO = "memoria/nexus.db"


def criar_banco():

    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memoria (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pergunta TEXT,
            resposta TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conhecimento (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entidade TEXT,
            relacao TEXT,
            valor TEXT,
            contexto TEXT,
            origem TEXT,
            embedding TEXT
        )
    """)

    colunas = [
        linha[1]
        for linha in cursor.execute(
            "PRAGMA table_info(conhecimento)"
        )
    ]

    if "embedding" not in colunas:

        cursor.execute(
            "ALTER TABLE conhecimento "
            "ADD COLUMN embedding TEXT"
        )

        print(
            "NEXUS_AI: coluna embedding adicionada."
        )

    conexao.commit()
    conexao.close()


def salvar(pergunta, resposta):

    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute(
        """
        INSERT INTO memoria
        (pergunta, resposta)
        VALUES (?, ?)
        """,
        (pergunta, resposta)
    )

    conexao.commit()
    conexao.close()


def lembrar(pergunta):

    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute(
        """
        SELECT resposta
        FROM memoria
        WHERE pergunta = ?
        """,
        (pergunta,)
    )

    resultado = cursor.fetchone()

    conexao.close()

    if resultado:
        return resultado[0]

    return "Não encontrei essa informação."


def salvar_conhecimento(
    entidade,
    relacao,
    valor,
    contexto=None,
    origem=None,
    embedding=None
):

    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute(
        """
        INSERT INTO conhecimento
        (
            entidade,
            relacao,
            valor,
            contexto,
            origem,
            embedding
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            entidade,
            relacao,
            valor,
            contexto,
            origem,
            embedding
        )
    )

    conexao.commit()
    conexao.close()

    print(
        f"NEXUS_AI: Conhecimento guardado: "
        f"{entidade} → {relacao} → {valor}"
    )


def buscar_conhecimento(entidade):

    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute(
        """
        SELECT
            entidade,
            relacao,
            valor,
            contexto,
            origem,
            embedding
        FROM conhecimento
        WHERE entidade = ?
        """,
        (entidade,)
    )

    resultados = cursor.fetchall()

    conexao.close()

    return resultados


def buscar_todos_conhecimentos():

    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute(
        """
        SELECT
            entidade,
            relacao,
            valor,
            contexto,
            origem,
            embedding
        FROM conhecimento
        """
    )

    resultados = cursor.fetchall()

    conexao.close()

    return resultados


def buscar_todos_conhecimentos_com_embedding():

    conexao = sqlite3.connect(CAMINHO_BANCO)
    cursor = conexao.cursor()

    cursor.execute(
        """
        SELECT
            id,
            entidade,
            relacao,
            valor,
            contexto,
            origem,
            embedding
        FROM conhecimento
        WHERE embedding IS NOT NULL
        """
    )

    resultados = cursor.fetchall()

    conexao.close()

    return resultados


def buscar_conhecimento_semantico(termo):

    resultados = buscar_todos_conhecimentos()

    termo = termo.lower()

    encontrados = []

    for item in resultados:

        entidade, relacao, valor, contexto, origem, embedding = item

        texto = " ".join([
            str(entidade or ""),
            str(relacao or ""),
            str(valor or ""),
            str(contexto or ""),
            str(origem or "")
        ]).lower()

        if termo in texto:

            encontrados.append(item)

    return encontrados


criar_banco()

print("Memória da NEXUS_AI pronta!")
