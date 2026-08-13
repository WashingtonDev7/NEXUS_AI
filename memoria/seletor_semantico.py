import json
import math

from memoria.banco import (
    buscar_todos_conhecimentos
)

from memoria.embeddings import gerar_embedding


class SeletorSemantico:

    def _similaridade_cosseno(self, vetor_a, vetor_b):

        produto = sum(
            a * b
            for a, b in zip(vetor_a, vetor_b)
        )

        norma_a = math.sqrt(
            sum(a * a for a in vetor_a)
        )

        norma_b = math.sqrt(
            sum(b * b for b in vetor_b)
        )

        if norma_a == 0 or norma_b == 0:
            return 0.0

        return produto / (norma_a * norma_b)

    def _gerar_texto_memoria(
        self,
        entidade,
        relacao,
        valor,
        contexto,
        origem
    ):

        return " | ".join([
            str(entidade or ""),
            str(relacao or ""),
            str(valor or ""),
            str(contexto or ""),
            str(origem or "")
        ])

    def selecionar(
        self,
        pergunta,
        entidade=None,
        objeto=None,
        atributos=None,
        contexto=None,
        limite=5
    ):

        resultados = buscar_todos_conhecimentos()

        if not resultados:
            return []

        pergunta_original = pergunta or ""
        pergunta = pergunta_original.lower()

        entidade = (
            entidade.lower()
            if entidade
            else ""
        )

        objeto = (
            objeto.lower()
            if objeto
            else ""
        )

        contexto = (
            contexto.lower()
            if contexto
            else ""
        )

        atributos = atributos or []

        atributos = [
            atributo.lower()
            for atributo in atributos
            if atributo
        ]

        palavras = set(
            palavra.strip(
                ".,!?;:()[]{}"
            )
            for palavra in pergunta.split()
            if len(
                palavra.strip(
                    ".,!?;:()[]{}"
                )
            ) > 2
        )

        palavras_ignoradas = {
            "qual",
            "quais",
            "que",
            "quem",
            "como",
            "onde",
            "quando",
            "por",
            "porque",
            "para",
            "uma",
            "umas",
            "uns",
            "dos",
            "das",
            "com",
            "está",
            "esta",
            "esse",
            "essa",
            "isso",
            "sobre"
        }

        palavras = {
            palavra
            for palavra in palavras
            if palavra not in palavras_ignoradas
        }

        # ==========================================
        # EMBEDDING DA PERGUNTA
        # ==========================================

        vetor_pergunta = None

        try:

            vetor_pergunta = gerar_embedding(
                pergunta_original
            )

            print(
                "NEXUS_AI: embedding da pergunta gerado."
            )

        except Exception as erro:

            print(
                "NEXUS_AI: erro ao gerar embedding: "
                f"{erro}"
            )

        # ==========================================
        # PONTUAÇÃO
        # ==========================================

        pontuados = []

        for item in resultados:

            # O banco agora retorna 6 campos.
            (
                entidade_memoria,
                relacao,
                valor,
                contexto_memoria,
                origem,
                embedding_json
            ) = item

            entidade_texto = str(
                entidade_memoria or ""
            ).lower()

            relacao_texto = str(
                relacao or ""
            ).lower()

            valor_texto = str(
                valor or ""
            ).lower()

            contexto_texto = str(
                contexto_memoria or ""
            ).lower()

            origem_texto = str(
                origem or ""
            ).lower()

            pontos_textuais = 0

            # ==========================================
            # 1. ENTIDADE
            # ==========================================

            if entidade:

                if entidade == entidade_texto:
                    pontos_textuais += 20

                elif entidade in entidade_texto:
                    pontos_textuais += 10

            # ==========================================
            # 2. OBJETO
            # ==========================================

            if objeto:

                objeto_normalizado = objeto.replace(
                    "núcleo",
                    "nucleo"
                )

                if (
                    objeto_normalizado in valor_texto
                    or objeto_normalizado in relacao_texto
                    or objeto_normalizado in contexto_texto
                ):
                    pontos_textuais += 20

            # ==========================================
            # 3. ATRIBUTOS
            # ==========================================

            for atributo in atributos:

                atributo_normalizado = atributo.replace(
                    "importante",
                    "importancia"
                )

                if atributo_normalizado in valor_texto:
                    pontos_textuais += 8

                if atributo_normalizado in contexto_texto:
                    pontos_textuais += 5

                if atributo_normalizado in relacao_texto:
                    pontos_textuais += 4

            # ==========================================
            # 4. PALAVRAS DA PERGUNTA
            # ==========================================

            for palavra in palavras:

                if palavra in entidade_texto:
                    pontos_textuais += 3

                if palavra in relacao_texto:
                    pontos_textuais += 4

                if palavra in valor_texto:
                    pontos_textuais += 8

                if palavra in contexto_texto:
                    pontos_textuais += 3

                if palavra in origem_texto:
                    pontos_textuais += 1

            # ==========================================
            # 5. SINÔNIMOS
            # ==========================================

            sinonimos = {

                "núcleo": [
                    "nucleo",
                    "core",
                    "centro"
                ],

                "memória": [
                    "memoria",
                    "lembranca",
                    "conhecimento"
                ],

                "possui": [
                    "tem",
                    "possui",
                    "contém",
                    "armazena"
                ],

                "satélite": [
                    "satelite",
                    "satellite",
                    "orbital"
                ]
            }

            termos_semanticos = set()

            for palavra, relacionados in sinonimos.items():

                if (
                    palavra in palavras
                    or palavra == objeto
                    or palavra in atributos
                ):

                    termos_semanticos.update(
                        relacionados
                    )

            for termo in termos_semanticos:

                if termo in valor_texto:
                    pontos_textuais += 10

                if termo in relacao_texto:
                    pontos_textuais += 5

                if termo in contexto_texto:
                    pontos_textuais += 4

            # ==========================================
            # 6. CONTEXTO
            # ==========================================

            if contexto:

                if contexto in contexto_texto:
                    pontos_textuais += 10

                if contexto in origem_texto:
                    pontos_textuais += 5

            # ==========================================
            # 7. SIMILARIDADE VETORIAL
            # ==========================================

            similaridade = 0.0

            if (
                vetor_pergunta is not None
                and embedding_json
            ):

                try:

                    vetor_memoria = json.loads(
                        embedding_json
                    )

                    similaridade = (
                        self._similaridade_cosseno(
                            vetor_pergunta,
                            vetor_memoria
                        )
                    )

                except (
                    json.JSONDecodeError,
                    TypeError,
                    ValueError
                ):

                    similaridade = 0.0

            pontos_vetoriais = (
                similaridade * 30
            )

            # ==========================================
            # 8. SCORE FINAL
            # ==========================================

            pontos_finais = (
                pontos_textuais
                + pontos_vetoriais
            )

            print(
                f"Memória: {valor} | "
                f"textual={pontos_textuais} | "
                f"vetorial={similaridade:.4f} | "
                f"final={pontos_finais:.2f}"
            )

            # Mantemos somente 5 campos na saída.
            # O embedding fica interno ao seletor.
            item_saida = (
                entidade_memoria,
                relacao,
                valor,
                contexto_memoria,
                origem
            )

            pontuados.append(
                (
                    pontos_finais,
                    item_saida
                )
            )

        # ==========================================
        # ORDENAR
        # ==========================================

        pontuados.sort(
            key=lambda x: x[0],
            reverse=True
        )

        selecionados = []

        for pontos, item in pontuados:

            if pontos <= 0:
                continue

            selecionados.append(item)

            if len(selecionados) >= limite:
                break

        return selecionados


def selecionar_conhecimento(
    pergunta,
    entidade=None,
    objeto=None,
    atributos=None,
    contexto=None,
    limite=5
):

    seletor = SeletorSemantico()

    return seletor.selecionar(
        pergunta,
        entidade=entidade,
        objeto=objeto,
        atributos=atributos,
        contexto=contexto,
        limite=limite
    )
