"""
Executor da NEXUS.
Executa o plano definido pelo planejador.
"""

from cerebro.estado import EstadoPensamento
from cerebro.analisador import AnalisadorNexus
from provedores.ollama import ProvedorOllama
from memoria.memoria import guardar_informacao, buscar_memoria, buscar_aproximado
from internet.buscador import pesquisar
from internet.coletor import coletar


class ExecutorNexus:

    def __init__(self):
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

        # conversa, codigo, resumo, analise → conhecimento interno + Ollama
        return self._executar_conhecimento(estado)

    # ------------------------------------------------------------------
    def _executar_guardar(self, estado: EstadoPensamento) -> EstadoPensamento:
        pergunta = estado.pergunta
        texto = pergunta.lower()

        # Extração simples de "meu nome é X"
        if "meu nome é" in texto or "me chamo" in texto:
            for sep in ["meu nome é", "me chamo", "eu sou"]:
                if sep in texto:
                    nome = pergunta.split(sep, 1)[-1].strip(" .!")
                    guardar_informacao("Qual meu nome?", nome)
                    estado.resposta = f"Entendido! Vou lembrar que seu nome é {nome}."
                    estado.confianca += 30
                    return estado

        # Guardar genérico: "guarde que ..."
        if "guarde" in texto or "salva" in texto or "anote" in texto:
            conteudo = pergunta
            for palavra in ["guarde que", "guarda que", "salva que", "anote que", "lembre que"]:
                if palavra in texto:
                    conteudo = pergunta.lower().split(palavra, 1)[-1].strip()
                    break
            chave = f"Nota: {conteudo[:60]}"
            guardar_informacao(chave, conteudo)
            estado.resposta = "Informação guardada na memória com sucesso."
            estado.confianca += 25
            return estado

        estado.resposta = "Não consegui identificar exatamente o que devo guardar. Pode ser mais específico?"
        return estado

    # ------------------------------------------------------------------
    def _executar_buscar_memoria(self, estado: EstadoPensamento) -> EstadoPensamento:
        resultado = buscar_aproximado(estado.pergunta)

        if resultado and resultado != "Não encontrei essa informação.":
            estado.adicionar_info(resultado, origem="memoria")
            estado.resposta = resultado
            estado.confianca += 35
        else:
            estado.resposta = "Não encontrei nada sobre isso na minha memória ainda."
            estado.confianca += 10

        return estado

    # ------------------------------------------------------------------
    def _executar_pesquisa(self, estado: EstadoPensamento) -> EstadoPensamento:
        estado.adicionar_info("Iniciando pesquisa na internet...", origem="executor")

        try:
            links = pesquisar(estado.pergunta)
        except Exception as e:
            estado.adicionar_info(f"Erro na busca: {e}", origem="executor")
            links = []

        if not links:
            estado.adicionar_info("Nenhum link encontrado.", origem="executor")
            # Fallback para conhecimento interno
            return self._executar_conhecimento(estado)

        fontes_conteudo = []
        for i, link in enumerate(links[:4], 1):
            print(f"  → Lendo fonte {i}/{min(len(links), 4)}: {link[:70]}...")
            try:
                conteudo = coletar(link)
                if conteudo and len(conteudo) > 150:
                    fontes_conteudo.append(conteudo)
                    estado.adicionar_fonte(link)
            except Exception:
                continue

        if not fontes_conteudo:
            estado.adicionar_info("Não consegui extrair conteúdo útil das páginas.", origem="executor")
            return self._executar_conhecimento(estado)

        print(f"  → Analisando {len(fontes_conteudo)} fontes com Ollama...")
        analise = self.analisador.analisar(estado.pergunta, fontes_conteudo)

        if analise:
            estado.adicionar_info(analise, origem="analise")
            estado.resposta = analise
            estado.confianca += 25
        else:
            estado.adicionar_info("A análise não retornou conteúdo útil.", origem="executor")

        return estado

    # ------------------------------------------------------------------
    def _executar_conhecimento(self, estado: EstadoPensamento) -> EstadoPensamento:
        # Primeiro tenta memória aproximada
        memoria = buscar_aproximado(estado.pergunta)
        if memoria and memoria != "Não encontrei essa informação.":
            estado.adicionar_info(memoria, origem="memoria")

        prompt = f"""Você é a NEXUS_AI.

Responda à pergunta do usuário de forma clara, natural e objetiva em português brasileiro.
Não invente informações. Se não souber, diga que não tem certeza.

Pergunta do usuário:
{estado.pergunta}

Resposta:"""

        print("  → Consultando modelo local (Ollama)...")
        try:
            resposta = self.provedor.gerar(prompt)
            if resposta and "Erro no Ollama" not in resposta:
                estado.adicionar_info(resposta, origem="ollama")
                estado.resposta = resposta
                estado.confianca += 20
            else:
                estado.resposta = (
                    "No momento não consegui gerar uma resposta com o modelo local. "
                    "Verifique se o Ollama está rodando (ollama serve)."
                )
        except Exception as e:
            estado.resposta = f"Erro ao consultar o modelo: {e}"

        return estado
