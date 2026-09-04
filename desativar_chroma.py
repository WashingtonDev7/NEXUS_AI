from pathlib import Path

p = Path(r".\cerebro\executor.py")
s = p.read_text(encoding="utf-8")

inicio = s.index(
    "        # ======================================================\n"
    "        # CHROMADB / RAG\n"
)

fim = s.index(
    "        # ======================================================\n"
    "        # MONTAR CONTEXTO UNIFICADO",
    inicio
)

novo = '''        # ======================================================
        # CHROMADB / RAG
        # ======================================================

        # A memória vetorial continua armazenada no banco,
        # mas não é usada automaticamente durante a conversa.
        contexto_chroma = ""

        print(
            "  → ChromaDB: desativado para conversa automática."
        )

'''

p.write_text(
    s[:inicio] + novo + s[fim:],
    encoding="utf-8"
)

print("OK: ChromaDB removido das respostas automáticas.")
