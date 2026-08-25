"""
Memória semântica da NEXUS_AI usando txtai.

Responsável por:
- armazenar conhecimentos
- indexar textos semanticamente
- buscar informações relacionadas
- persistir o índice em disco
"""

from pathlib import Path

from txtai.embeddings import Embeddings


class MemoriaTxtai:

    def __init__(self):
        self.pasta = Path("dados/memoria_txtai")
        self.pasta.mkdir(parents=True, exist_ok=True)

        self.indice = self.pasta / "indice"

        self.embeddings = Embeddings(
            {
                "method": "sentence-transformers",
                "path": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
                "content": True
            }
        )

        self.documentos = []
        self.proximo_id = 0

        self._carregar()

    def _carregar(self):
        """Carrega o índice salvo, se existir."""

        if self.indice.exists():
            try:
                self.embeddings.load(str(self.indice))

                print("Memória txtai carregada!")

                # Recupera o próximo ID disponível
                self.proximo_id = len(self.embeddings)

            except Exception as erro:
                print(
                    f"Memória txtai não pôde ser carregada: {erro}"
                )

    def salvar(self):
        """Salva o índice semanticamente no disco."""

        try:
            self.embeddings.save(str(self.indice))

        except Exception as erro:
            print(
                f"Erro ao salvar memória txtai: {erro}"
            )

    def adicionar(
        self,
        texto: str,
        origem: str = "nexus"
    ):
        """
        Adiciona um conhecimento à memória semântica.
        """

        texto = texto.strip()

        if not texto:
            return False

        try:
            documento = {
                "id": self.proximo_id,
                "text": texto,
                "origem": origem
            }

            self.documentos.append(documento)

            # txtai recebe texto puro.
            # A origem fica registrada localmente no documento.
            self.embeddings.upsert(
                [
                    (
                        self.proximo_id,
                        texto
                    )
                ]
            )

            self.proximo_id += 1

            self.salvar()

            print(
                f"Memória txtai: conhecimento adicionado → {texto[:80]}"
            )

            return True

        except Exception as erro:
            print(
                f"Erro ao adicionar conhecimento no txtai: {erro}"
            )

            return False

    def buscar(
        self,
        consulta: str,
        limite: int = 5
    ):
        """
        Busca semanticamente conhecimentos relacionados.
        """

        try:
            resultados = self.embeddings.search(
                consulta,
                limite
            )

            encontrados = []

            for resultado in resultados:

                encontrados.append(
                    {
                        "score": resultado.get("score", 0),
                        "texto": resultado.get("text", ""),
                        "origem": "nexus"
                    }
                )

            return encontrados

        except Exception as erro:
            print(
                f"Erro na busca semântica txtai: {erro}"
            )

            return []


memoria_txtai = MemoriaTxtai()