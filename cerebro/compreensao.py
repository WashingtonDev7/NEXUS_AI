class Compreensao:

    def analisar(self, percepcao):

        if not percepcao:
            return {
                "intencao": "vazia",
                "texto": "",
                "texto_normalizado": "",
                "entidade": None,
                "objeto": None,
                "atributo": None,
                "tempo": None,
                "ambiguidades": []
            }

        texto_original = percepcao.get(
            "texto_original",
            ""
        )

        texto = percepcao.get(
            "texto_normalizado",
            ""
        )

        return {
            "intencao": self._identificar_intencao(texto),
            "texto": texto_original,
            "texto_normalizado": texto,
            "entidade": self._identificar_entidade(texto),
            "objeto": self._identificar_objeto(texto),
            "atributo": self._identificar_atributo(texto),
            "tempo": self._identificar_tempo(texto),
            "ambiguidades": self._identificar_ambiguidades(texto)
        }

    def _identificar_intencao(self, texto):

        if not texto:
            return "vazia"

        palavras_comando = [
            "faça",
            "faca",
            "execute",
            "crie",
            "abra",
            "rode",
            "inicie",
            "iniciar"
        ]

        if any(
            palavra in texto
            for palavra in palavras_comando
        ):
            return "comando"

        palavras_pesquisa = [
            "pesquise",
            "procure",
            "busque",
            "pesquisar",
            "buscar",
            "investigue",
            "investigar"
        ]

        if any(
            palavra in texto
            for palavra in palavras_pesquisa
        ):
            return "pesquisa"

        palavras_pergunta = [
            "qual",
            "quais",
            "quem",
            "onde",
            "quando",
            "como",
            "por que",
            "porque",
            "o que",
            "quanto",
            "quantos",
            "quantas"
        ]

        if "?" in texto:
            return "pergunta"

        if any(
            texto.startswith(palavra)
            for palavra in palavras_pergunta
        ):
            return "pergunta"

        return "conversa"

    def _identificar_entidade(self, texto):

        entidades = [
            "nexus_ai",
            "nexus",
            "terra",
            "sol",
            "lua",
            "marte",
            "jupiter",
            "saturno",
            "urano",
            "netuno",
            "starlink",
            "ollama",
            "python",
            "ubuntu",
            "linux",
            "amd",
            "nvidia",
            "pytorch",
            "rocm"
        ]

        for entidade in entidades:

            if entidade in texto:
                return entidade

        return None

    def _identificar_objeto(self, texto):

        objetos = [
            "idade",
            "arquitetura",
            "memória",
            "memoria",
            "núcleo",
            "nucleo",
            "modelo",
            "satélite",
            "satelite",
            "código",
            "codigo",
            "nome",
            "capacidade",
            "posição",
            "posicao",
            "massa",
            "altitude",
            "órbita",
            "orbita",
            "função",
            "funcao",
            "status",
            "fabricante",
            "versão",
            "versao",
            "data",
            "tempo"
        ]

        for objeto in objetos:

            if objeto in texto:
                return objeto

        return None

    def _identificar_atributo(self, texto):

        atributos = [
            "idade",
            "importante",
            "importância",
            "importancia",
            "posição",
            "posicao",
            "valor",
            "nome",
            "capacidade",
            "localização",
            "localizacao",
            "massa",
            "altitude",
            "órbita",
            "orbita",
            "função",
            "funcao",
            "status",
            "fabricante",
            "modelo",
            "versão",
            "versao",
            "data"
        ]

        encontrados = []

        for atributo in atributos:

            if atributo in texto:
                encontrados.append(atributo)

        return encontrados if encontrados else None

    def _identificar_tempo(self, texto):

        referencias = [
            "atualmente",
            "agora",
            "hoje",
            "ontem",
            "amanhã",
            "amanha",
            "recentemente",
            "último",
            "última",
            "ultimo",
            "ultima"
        ]

        for referencia in referencias:

            if referencia in texto:
                return referencia

        return None

    def _identificar_ambiguidades(self, texto):

        ambiguidades = []

        if "mais importante" in texto:
            ambiguidades.append({
                "termo": "mais importante",
                "motivo": "o critério de importância não foi definido"
            })

        if "melhor" in texto:
            ambiguidades.append({
                "termo": "melhor",
                "motivo": "o critério de comparação não foi definido"
            })

        if "maior" in texto:
            ambiguidades.append({
                "termo": "maior",
                "motivo": "não foi definido em qual aspecto"
            })

        if "posição" in texto or "posicao" in texto:
            ambiguidades.append({
                "termo": "posição",
                "motivo": "pode significar posição orbital, geográfica ou posição no céu"
            })

        return ambiguidades
