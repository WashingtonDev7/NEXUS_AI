"""
Executor da NEXUS.
Executa o plano definido pelo planejador.
"""

from cerebro.estado import EstadoPensamento
from cerebro.analisador import AnalisadorNexus
from provedores.ollama import ProvedorOllama
from provedores.roteador import RoteadorIA
from memoria.memoria import guardar_informacao, buscar_memoria, buscar_aproximado
from memoria.seletor_semantico import selecionar_conhecimento
from internet.buscador import pesquisar
from internet.coletor import coletar
from media.gateway import gateway


class ExecutorNexus:

    def __init__(self):
        self.roteador = RoteadorIA()
        self.provedor = ProvedorOllama()
        self.analisador = AnalisadorNexus()

    def executar(self, estado: EstadoPensamento) -> EstadoPensamento:
        intencao = estado.intencao or "conversa"

        if intencao == "memoria_guardar":
            return self._executar_guardar(estado)

        if intencao == "memoria_buscar":
            return self._executar_buscar_memoria(estado)

        if intencao == "pesquisa":
            return self._executar_pesquisa(estado)

        if intencao == "video":
            return self._executar_video(estado)

        if intencao == "imagem":
            return self._executar_imagem(estado)

        # conversa, codigo, resumo, analise → conhecimento interno + Ollama
        return self._executar_conhecimento(estado)

    # ------------------------------------------------------------------
    def _executar_guardar(self, estado: EstadoPensamento) -> EstadoPensamento:
        pergunta = estado.pergunta.strip()
        texto = pergunta.lower()

        # --------------------------------------------------------------
        # IDENTIDADE DO USUÁRIO
        # Exemplos:
        #   "meu nome é Washington"
        #   "me chamo Washington"
        #   "eu sou Washington"
        # --------------------------------------------------------------

        marcadores_nome = [
            "meu nome é",
            "meu nome e",
            "me chamo",
            "eu sou"
        ]

        for marcador in marcadores_nome:
            if marcador in texto:
                partes = pergunta.split(marcador, 1)

                if len(partes) == 2:
                    nome = partes[1].strip(" .!?")

                    if nome:
                        guardar_informacao(
                            "Qual meu nome?",
                            nome
                        )

                        estado.resposta = (
                            f"Entendido! Vou lembrar que seu nome é {nome}."
                        )
                        estado.adicionar_info(
                            f"Nome do usuário armazenado: {nome}",
                            origem="memoria"
                        )
                        estado.confianca += 30
                        return estado

        # --------------------------------------------------------------
        # MEMÓRIA GENÉRICA
        # --------------------------------------------------------------

        if any(
            palavra in texto
            for palavra in [
                "guarde",
                "guarda",
                "salva",
                "salvar",
                "anote",
                "anotar",
                "lembre"
            ]
        ):
            conteudo = pergunta

            for palavra in [
                "guarde que",
                "guarda que",
                "salva que",
                "salvar que",
                "anote que",
                "anotar que",
                "lembre que"
            ]:
                if palavra in texto:
                    conteudo = pergunta.split(
                        palavra,
                        1
                    )[-1].strip()
                    break

            chave = f"Nota: {conteudo[:60]}"

            guardar_informacao(
                chave,
                conteudo
            )

            estado.resposta = (
                "Informação guardada na memória com sucesso."
            )
            estado.confianca += 25
            return estado

        estado.resposta = (
            "Não consegui identificar exatamente "
            "o que devo guardar."
        )

        return estado

    # ------------------------------------------------------------------
    def _executar_buscar_memoria(
        self,
        estado: EstadoPensamento
    ) -> EstadoPensamento:

        pergunta = estado.pergunta.strip().lower()

        # --------------------------------------------------------------
        # IDENTIDADE DO USUÁRIO
        # --------------------------------------------------------------
        # Perguntas como:
        #   "quem sou eu?"
        #   "qual é meu nome?"
        #   "qual meu nome?"
        #   "você sabe meu nome?"
        #
        # consultam diretamente a memória do nome.
        # --------------------------------------------------------------

        perguntas_identidade = [
            "quem sou eu",
            "quem eu sou",
            "qual meu nome",
            "qual e meu nome",
            "voce sabe meu nome",
        ]

        eh_identidade = any(
            frase in pergunta
            for frase in perguntas_identidade
        )

        if eh_identidade:

            resultado = buscar_memoria("Qual meu nome?")

            if resultado and resultado != "Não encontrei essa informação.":

                estado.adicionar_info(
                    resultado,
                    origem="memoria"
                )

                estado.resposta = (
                    f"Você é {resultado}."
                )

                estado.confianca += 40

                return estado

            estado.resposta = (
                "Ainda não sei seu nome. "
                "Você pode me dizer, por exemplo: "
                "eu sou Washington."
            )

            estado.confianca += 15

            return estado

        # --------------------------------------------------------------
        # BUSCA NORMAL NA MEMÓRIA
        # --------------------------------------------------------------

        resultado = buscar_aproximado(
            estado.pergunta
        )

        if (
            resultado
            and resultado != "Não encontrei essa informação."
        ):

            estado.adicionar_info(
                resultado,
                origem="memoria"
            )

            estado.resposta = resultado
            estado.confianca += 35

        else:

            estado.resposta = (
                "Não encontrei nada sobre isso "
                "na minha memória ainda."
            )

            estado.confianca += 10

        return estado

    # ------------------------------------------------------------------
    def _executar_pesquisa(self, estado: EstadoPensamento) -> EstadoPensamento:
        """
        Pesquisa na internet e usa o RoteadorIA para analisar as fontes.

        Fluxo:
        NEXUS → Buscador → Coletor → Gemini → Ollama (fallback)
        """

        estado.adicionar_info(
            "Iniciando pesquisa na internet...",
            origem="executor"
        )

        print(f"NEXUS pesquisando: {estado.pergunta}")

        try:
            links = pesquisar(estado.pergunta)
        except Exception as erro:
            estado.adicionar_info(
                f"Erro na busca: {erro}",
                origem="executor"
            )
            links = []

        if not links:
            estado.adicionar_info(
                "Nenhum link encontrado.",
                origem="executor"
            )

            print("  → Nenhuma fonte encontrada. Usando conhecimento interno...")
            return self._executar_conhecimento(estado)

        fontes_conteudo = []

        for i, link in enumerate(links[:4], 1):

            print(
                f"  → Lendo fonte {i}/{min(len(links), 4)}: "
                f"{link[:100]}..."
            )

            try:
                conteudo = coletar(link)

                if conteudo and len(conteudo) > 150:
                    fontes_conteudo.append(conteudo)
                    estado.adicionar_fonte(link)

            except Exception as erro:
                print(f"  → Falha ao ler fonte: {erro}")
                continue

        if not fontes_conteudo:
            estado.adicionar_info(
                "Não consegui extrair conteúdo útil das páginas.",
                origem="executor"
            )

            print("  → Nenhuma fonte pôde ser analisada.")
            return self._executar_conhecimento(estado)

        print(
            f"  → Encontradas {len(fontes_conteudo)} fontes úteis."
        )

        # --------------------------------------------------------------
        # PREPARA O CONTEÚDO PARA O MODELO
        # --------------------------------------------------------------

        conteudos = []
        total_chars = 0
        limite = 10000

        for fonte in fontes_conteudo:

            if total_chars >= limite:
                break

            pedaco = fonte[:2500]

            conteudos.append(pedaco)
            total_chars += len(pedaco)

        texto_fontes = "\n\n--- FONTE ---\n\n".join(conteudos)

        prompt = f"""Você é o cérebro de análise da NEXUS_AI.

O usuário fez a seguinte pergunta:

{estado.pergunta}

A NEXUS_AI pesquisou a internet e encontrou as fontes abaixo.

Analise as informações das fontes e responda à pergunta.

REGRAS:
- Responda em português brasileiro.
- Seja claro e objetivo.
- Use somente informações presentes nas fontes.
- Não invente informações.
- Se houver informações conflitantes, explique.
- Não fale que você é Gemini.
- Não diga que não tem acesso à internet.
- Responda diretamente ao usuário.

FONTES:

{texto_fontes}

RESPOSTA:
"""

        # --------------------------------------------------------------
        # GEMINI / OLLAMA
        # --------------------------------------------------------------

        provedor = self.roteador.escolher(estado.pergunta)

        if provedor:

            print(
                f"  → Analisando fontes com {provedor.nome}..."
            )

            try:

                resposta = provedor.gerar(prompt)

                if resposta and not resposta.lower().startswith("erro no"):

                    estado.adicionar_info(
                        resposta,
                        origem=provedor.nome.lower()
                    )

                    estado.resposta = resposta
                    estado.confianca += 25

                    print(
                        f"  → Análise concluída com {provedor.nome}."
                    )

                    return estado

                print(
                    f"  → {provedor.nome} falhou. "
                    "Ativando fallback..."
                )

            except Exception as erro:

                print(
                    f"  → Erro no {provedor.nome}: {erro}"
                )

                print(
                    "  → Ativando fallback Ollama..."
                )

        # --------------------------------------------------------------
        # FALLBACK OLLAMA
        # --------------------------------------------------------------

        print("  → Analisando fontes com Ollama (fallback)...")

        try:

            resposta = self.provedor.gerar(prompt)

            if resposta and "Erro no Ollama" not in resposta:

                estado.adicionar_info(
                    resposta,
                    origem="ollama"
                )

                estado.resposta = resposta
                estado.confianca += 20

                print(
                    "  → Análise concluída com Ollama."
                )

            else:

                estado.resposta = (
                    "Não consegui analisar as fontes "
                    "com os modelos disponíveis."
                )

        except Exception as erro:

            estado.resposta = (
                f"Erro ao analisar as fontes: {erro}"
            )

        return estado

    # ------------------------------------------------------------------
    def _executar_video(self, estado: EstadoPensamento) -> EstadoPensamento:
        """
        Gera um vídeo usando o Media Gateway.

        Fluxo:
        NEXUS → Executor → Media Gateway → Video Router → provedor
        """

        print("  → Solicitação de vídeo detectada.")
        print("  → NEXUS → Media Gateway → Video Router")

        prompt = estado.pergunta

        try:

            resultado = gateway.gerar_video(
                prompt=prompt,
                duracao=5
            )

            if resultado.get("sucesso"):

                dados = resultado.get(
                    "resultado",
                    {}
                )

                # O Video Router pode retornar informações
                # diferentes dependendo do provedor.
                arquivo_video = dados.get(
                    "arquivo",
                    "processamento iniciado"
                )

                estado.resposta = (
                    "Vídeo enviado para geração com sucesso!\n"
                    f"Resultado: {arquivo_video}"
                )

                estado.adicionar_info(
                    (
                        "Vídeo enviado ao provedor "
                        f"{resultado.get('provedor', 'desconhecido')}. "
                        f"Resultado: {arquivo_video}"
                    ),
                    origem="video"
                )

                estado.confianca += 40

            else:

                estado.resposta = (
                    "Não consegui gerar o vídeo no momento.\n"
                    f"Motivo: {resultado.get('erro', 'erro desconhecido')}"
                )

                estado.adicionar_info(
                    resultado.get(
                        "erro",
                        "Falha desconhecida na geração do vídeo."
                    ),
                    origem="video"
                )

                estado.confianca += 5

        except Exception as erro:

            estado.resposta = (
                f"Erro ao gerar vídeo: {erro}"
            )

        return estado

    # ------------------------------------------------------------------
    def _executar_imagem(self, estado: EstadoPensamento) -> EstadoPensamento:
        """
        Gera uma imagem usando o Media Gateway.

        A NEXUS recebe a solicitação do usuário e encaminha
        para o provedor de imagem configurado.
        """

        print("  → Solicitação de imagem detectada.")
        print("  → NEXUS → Media Gateway → provedor de imagem")

        prompt = estado.pergunta

        try:
            # Se o pedido for uma imagem do próprio Washington,
            # usa automaticamente a foto de referência.
            texto_lower = prompt.lower()

            referencias_pessoais = [
                "minha", "meu", "mim", "eu", "me"
            ]

            palavras_visuais = [
                "imagem", "foto", "fotografia"
            ]

            # Ações que indicam transformação visual do próprio usuário.
            acoes_transformacao = [
                "me transforme",
                "me transforma",
                "me transformar",
                "me coloque",
                "me coloca",
                "me colocar",
                "me faça",
                "me faz",
                "me fazer",
                "crie eu",
                "cria eu",
                "criar eu",
                "faça eu",
                "faz eu",
                "fazer eu",
                "gere eu",
                "gera eu",
                "gerar eu",
                "quero eu",
                "coloque eu",
                "coloca eu"
            ]

            usar_referencia = (
                (
                    any(p in texto_lower for p in referencias_pessoais)
                    and any(p in texto_lower for p in palavras_visuais)
                )
                or any(p in texto_lower for p in acoes_transformacao)
            )

            resultado = gateway.gerar_imagem(
                prompt=prompt,
                largura=2048 if usar_referencia else 3840,
                altura=2048 if usar_referencia else 2160,
                usar_referencia=usar_referencia
            )

            if resultado.get("sucesso"):
                dados = resultado.get("resultado", {})
                arquivo = dados.get("arquivo", "arquivo não informado")

                estado.resposta = (
                    "Imagem gerada com sucesso!\n"
                    f"Arquivo: {arquivo}"
                )
                estado.adicionar_info(
                    f"Imagem gerada pelo provedor {resultado.get('provedor')}. "
                    f"Arquivo: {arquivo}",
                    origem="imagem"
                )
                estado.confianca += 40

            else:
                estado.resposta = (
                    "Não consegui gerar a imagem no momento.\n"
                    f"Motivo: {resultado.get('erro', 'erro desconhecido')}"
                )
                estado.confianca += 5

        except Exception as erro:
            estado.resposta = f"Erro ao gerar imagem: {erro}"

        return estado

    # ------------------------------------------------------------------
    def _executar_conhecimento(self, estado: EstadoPensamento) -> EstadoPensamento:
        # ==============================================================
        # 1. RECUPERA MEMÓRIA SEMÂNTICA
        # ==============================================================

        conhecimentos = []

        try:
            conhecimentos = selecionar_conhecimento(
                estado.pergunta,
                limite=5
            )

            if conhecimentos:
                print(
                    f"  → Memória semântica: "
                    f"{len(conhecimentos)} conhecimento(s) encontrado(s)."
                )

                for item in conhecimentos:
                    entidade, relacao, valor, contexto, origem = item

                    estado.adicionar_info(
                        f"{entidade} {relacao} {valor} "
                        f"(contexto: {contexto}, origem: {origem})",
                        origem="memoria_semantica"
                    )

        except Exception as erro:
            print(
                f"  → Memória semântica indisponível: {erro}"
            )

        # ==============================================================
        # 2. MEMÓRIA TRADICIONAL
        # ==============================================================

        memoria = buscar_aproximado(estado.pergunta)

        if memoria and memoria != "Não encontrei essa informação.":
            estado.adicionar_info(
                memoria,
                origem="memoria"
            )

        # ==============================================================
        # 3. CONSTRÓI O CONTEXTO DA MEMÓRIA
        # ==============================================================

        contexto_memoria = ""

        if conhecimentos:
            linhas = []

            for item in conhecimentos:
                entidade, relacao, valor, contexto, origem = item

                linhas.append(
                    f"- {entidade} {relacao} {valor} "
                    f"(contexto: {contexto}; origem: {origem})"
                )

            contexto_memoria = "\n".join(linhas)

        # ==============================================================
        # 4. PROMPT PARA O MODELO
        # ==============================================================

        prompt = f"""Você é a NEXUS_AI.

Responda à pergunta do usuário de forma clara, natural e objetiva
em português brasileiro.

Use a memória interna abaixo quando ela for relevante.

Não invente informações.
Se a memória não responder à pergunta, não finja que ela responde.
Se não souber, diga que não tem certeza.

MEMÓRIA INTERNA:
{contexto_memoria if contexto_memoria else "Nenhum conhecimento relevante encontrado."}

PERGUNTA DO USUÁRIO:
{estado.pergunta}

RESPOSTA:"""

        # ==============================================================
        # 5. ROTEADOR
        # ==============================================================

        provedor = self.roteador.escolher(estado.pergunta)

        if provedor:
            print(
                f"  → Consultando provedor: {provedor.nome}..."
            )

            try:
                resposta = provedor.gerar(prompt)

                if resposta and not resposta.startswith("Erro no "):
                    estado.adicionar_info(
                        resposta,
                        origem=provedor.nome.lower()
                    )

                    estado.resposta = resposta
                    estado.confianca += 20

                    return estado

                print(
                    f"  → {provedor.nome} falhou. "
                    "Ativando fallback..."
                )

            except Exception as erro:
                print(
                    f"  → Erro no {provedor.nome}: {erro}"
                )

                print(
                    "  → Ativando fallback..."
                )

        # ==============================================================
        # 6. FALLBACK LOCAL — OLLAMA
        # ==============================================================

        print(
            "  → Consultando modelo local (Ollama)..."
        )

        try:
            resposta = self.provedor.gerar(prompt)

            if resposta and "Erro no Ollama" not in resposta:
                estado.adicionar_info(
                    resposta,
                    origem="ollama"
                )

                estado.resposta = resposta
                estado.confianca += 20

            else:
                estado.resposta = (
                    "No momento não consegui gerar uma resposta "
                    "nem pelo provedor externo nem pelo modelo local."
                )

        except Exception as erro:
            estado.resposta = (
                f"Erro ao consultar os modelos: {erro}"
            )

        return estado
