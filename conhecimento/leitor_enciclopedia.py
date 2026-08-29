from pathlib import Path
import re


BASE = Path(r"F:\NEXUS\NEXUS_AI\enciclopedia_ferramentas")


# ==========================================================
# CONFIGURAÇÃO
# ==========================================================

EXTENSOES_TEXTO = {
    ".md",
    ".mdx",
    ".txt",
    ".rst",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
}

NOMES_PRIORITARIOS = {
    "readme.md",
    "readme.rst",
    "readme.txt",
    "documentation.md",
    "docs.md",
}

# Palavras muito comuns que não ajudam na busca.
STOPWORDS = {
    "a",
    "o",
    "as",
    "os",
    "um",
    "uma",
    "uns",
    "umas",
    "de",
    "da",
    "do",
    "das",
    "dos",
    "e",
    "é",
    "em",
    "no",
    "na",
    "nos",
    "nas",
    "por",
    "para",
    "com",
    "sem",
    "sobre",
    "que",
    "qual",
    "quais",
    "como",
    "onde",
    "quando",
    "porque",
    "porquê",
    "me",
    "eu",
    "você",
    "voce",
    "sua",
    "seu",
    "suas",
    "seus",
    "tem",
    "tenho",
    "ser",
    "sou",
    "foi",
    "foi",
    "faz",
    "fazer",
}


# ==========================================================
# DESCOBERTA DAS ENCICLOPÉDIAS
# ==========================================================

def listar_enciclopedias():
    """
    Descobre automaticamente todas as enciclopédias
    existentes dentro da pasta principal.
    """

    if not BASE.exists():
        return []

    return sorted(
        [
            pasta
            for pasta in BASE.iterdir()
            if pasta.is_dir()
        ],
        key=lambda p: p.name.lower()
    )


# ==========================================================
# DESCOBERTA DE ARQUIVOS
# ==========================================================

def arquivos_texto(pasta):
    """
    Encontra arquivos que possuem conteúdo escrito.
    """

    encontrados = []

    if not pasta.exists():
        return encontrados

    for arquivo in pasta.rglob("*"):

        if not arquivo.is_file():
            continue

        partes = {
            parte.lower()
            for parte in arquivo.parts
        }

        if ".git" in partes:
            continue

        if "node_modules" in partes:
            continue

        if "__pycache__" in partes:
            continue

        if arquivo.suffix.lower() in EXTENSOES_TEXTO:
            encontrados.append(arquivo)

    # README/documentação primeiro
    encontrados.sort(
        key=lambda p: (
            0 if p.name.lower() in NOMES_PRIORITARIOS else 1,
            len(p.parts),
            str(p).lower()
        )
    )

    return encontrados


# ==========================================================
# LEITURA
# ==========================================================

def ler_arquivo(caminho):
    """
    Lê um arquivo de texto da enciclopédia.
    """

    try:

        return caminho.read_text(
            encoding="utf-8",
            errors="ignore"
        )

    except Exception as erro:

        print(
            f"   Não foi possível ler {caminho}: {erro}"
        )

        return ""


# ==========================================================
# LEITURA DE UMA ENCICLOPÉDIA
# ==========================================================

def ler_enciclopedia(
    pasta,
    limite_por_arquivo=12000
):
    """
    Entra em uma enciclopédia e lê o conteúdo
    escrito encontrado dentro dela.
    """

    nome = pasta.name

    arquivos = arquivos_texto(pasta)

    resultado = []

    resultado.append(
        f"===== ENCICLOPÉDIA: {nome} ====="
    )

    resultado.append(
        f"Arquivos de texto encontrados: {len(arquivos)}"
    )

    for arquivo in arquivos:

        texto = ler_arquivo(arquivo)

        if not texto.strip():
            continue

        relativo = arquivo.relative_to(pasta)

        resultado.append("")

        resultado.append(
            f"--- ARQUIVO: {relativo} ---"
        )

        resultado.append(
            texto[:limite_por_arquivo]
        )

    resultado.append("")

    resultado.append(
        f"===== FIM DA ENCICLOPÉDIA: {nome} ====="
    )

    return "\n".join(resultado)


# ==========================================================
# LEITURA DE TODAS
# ==========================================================

def ler_todas_enciclopedias(
    limite_por_arquivo=12000
):
    """
    Entra em TODAS as enciclopédias e lê
    o conteúdo escrito encontrado.
    """

    enciclopedias = listar_enciclopedias()

    if not enciclopedias:
        return "Nenhuma enciclopédia encontrada."

    resultado = []

    resultado.append(
        f"TOTAL DE ENCICLOPÉDIAS: {len(enciclopedias)}"
    )

    resultado.append("")

    for numero, pasta in enumerate(
        enciclopedias,
        1
    ):

        print(
            f"[{numero}/{len(enciclopedias)}] "
            f"Lendo enciclopédia: {pasta.name}"
        )

        conteudo = ler_enciclopedia(
            pasta,
            limite_por_arquivo
        )

        resultado.append(conteudo)

        resultado.append("")

    return "\n".join(resultado)


# ==========================================================
# RESUMO
# ==========================================================

def resumo_enciclopedia():
    """
    Mostra quais enciclopédias existem
    e quantos arquivos possuem.
    """

    enciclopedias = listar_enciclopedias()

    if not enciclopedias:
        return (
            "A enciclopédia está vazia "
            "ou não foi encontrada."
        )

    linhas = []

    linhas.append(
        f"A enciclopédia da NEXUS possui "
        f"{len(enciclopedias)} enciclopédias."
    )

    linhas.append("")

    linhas.append(
        "ENCICLOPÉDIAS ENCONTRADAS:"
    )

    for pasta in enciclopedias:

        arquivos = arquivos_texto(pasta)

        linhas.append(
            f"- {pasta.name} "
            f"({len(arquivos)} arquivos de texto)"
        )

    return "\n".join(linhas)


# ==========================================================
# NORMALIZAÇÃO
# ==========================================================

def normalizar_texto(texto):
    """
    Normaliza texto para facilitar a busca.
    """

    texto = texto.lower()

    # Remove acentos de forma simples
    substituicoes = {
        "á": "a",
        "à": "a",
        "ã": "a",
        "â": "a",
        "ä": "a",
        "é": "e",
        "è": "e",
        "ê": "e",
        "ë": "e",
        "í": "i",
        "ì": "i",
        "î": "i",
        "ï": "i",
        "ó": "o",
        "ò": "o",
        "õ": "o",
        "ô": "o",
        "ö": "o",
        "ú": "u",
        "ù": "u",
        "û": "u",
        "ü": "u",
        "ç": "c",
    }

    for antigo, novo in substituicoes.items():
        texto = texto.replace(
            antigo,
            novo
        )

    return texto


# ==========================================================
# EXTRAÇÃO DAS PALAVRAS DA PERGUNTA
# ==========================================================

def extrair_termos(pergunta):
    """
    Extrai palavras relevantes da pergunta.
    """

    texto = normalizar_texto(pergunta)

    palavras = re.findall(
        r"[a-zA-Z0-9_+-]{3,}",
        texto
    )

    termos = []

    for palavra in palavras:

        if palavra in STOPWORDS:
            continue

        if palavra not in termos:
            termos.append(palavra)

    return termos


# ==========================================================
# PONTUAÇÃO
# ==========================================================

def pontuar_texto(
    pergunta,
    texto,
    nome_arquivo=""
):
    """
    Calcula o quanto um texto é relevante
    para determinada pergunta.
    """

    termos = extrair_termos(pergunta)

    if not termos:
        return 0

    texto_normalizado = normalizar_texto(
        texto
    )

    nome_normalizado = normalizar_texto(
        nome_arquivo
    )

    pontuacao = 0

    for termo in termos:

        ocorrencias = texto_normalizado.count(
            termo
        )

        if ocorrencias:
            pontuacao += min(
                ocorrencias,
                5
            )

        # Dá peso extra quando aparece
        # no nome do arquivo.
        if termo in nome_normalizado:
            pontuacao += 5

    return pontuacao


# ==========================================================
# EXTRAÇÃO DE TRECHOS
# ==========================================================

def extrair_trecho_relevante(
    pergunta,
    texto,
    tamanho=3500
):
    """
    Procura as regiões do documento que possuem
    maior concentração dos termos da pergunta.
    """

    if not texto.strip():
        return ""

    termos = extrair_termos(pergunta)

    if not termos:
        return texto[:tamanho]

    linhas = texto.splitlines()

    candidatos = []

    for indice, linha in enumerate(linhas):

        linha_normalizada = normalizar_texto(
            linha
        )

        pontos = 0

        for termo in termos:

            if termo in linha_normalizada:
                pontos += 1

        if pontos > 0:

            inicio = max(
                0,
                indice - 4
            )

            fim = min(
                len(linhas),
                indice + 7
            )

            bloco = "\n".join(
                linhas[inicio:fim]
            )

            candidatos.append(
                (
                    pontos,
                    indice,
                    bloco
                )
            )

    if not candidatos:

        return texto[:tamanho]

    candidatos.sort(
        key=lambda item: (
            -item[0],
            item[1]
        )
    )

    resultado = []
    caracteres = 0

    blocos_usados = set()

    for pontos, indice, bloco in candidatos:

        chave = bloco[:300]

        if chave in blocos_usados:
            continue

        blocos_usados.add(chave)

        if caracteres + len(bloco) > tamanho:
            break

        resultado.append(bloco)

        caracteres += len(bloco)

    if not resultado:
        return texto[:tamanho]

    return "\n\n...\n\n".join(
        resultado
    )


# ==========================================================
# BUSCA INTELIGENTE NA ENCICLOPÉDIA
# ==========================================================

def buscar_na_enciclopedia(
    pergunta,
    limite_resultados=5,
    limite_por_resultado=3500,
    pontuacao_minima=1
):
    """
    Pesquisa dentro de TODAS as enciclopédias.

    Retorna os documentos/trechos mais relevantes
    para a pergunta recebida.
    """

    pergunta = str(
        pergunta or ""
    ).strip()

    if not pergunta:
        return []

    resultados = []

    enciclopedias = listar_enciclopedias()

    for pasta in enciclopedias:

        arquivos = arquivos_texto(
            pasta
        )

        for arquivo in arquivos:

            texto = ler_arquivo(
                arquivo
            )

            if not texto.strip():
                continue

            relativo = arquivo.relative_to(
                pasta
            )

            pontuacao = pontuar_texto(
                pergunta,
                texto,
                str(relativo)
            )

            # Também considera o nome da enciclopédia.
            nome_enciclopedia = normalizar_texto(
                pasta.name
            )

            pergunta_normalizada = normalizar_texto(
                pergunta
            )

            if nome_enciclopedia:
                termos_nome = [
                    termo
                    for termo in extrair_termos(
                        pasta.name
                    )
                    if len(termo) >= 3
                ]

                for termo in termos_nome:

                    if termo in pergunta_normalizada:
                        pontuacao += 8

            if pontuacao < pontuacao_minima:
                continue

            trecho = extrair_trecho_relevante(
                pergunta,
                texto,
                tamanho=limite_por_resultado
            )

            resultados.append(
                {
                    "pontuacao": pontuacao,
                    "enciclopedia": pasta.name,
                    "arquivo": str(relativo),
                    "caminho": str(arquivo),
                    "trecho": trecho,
                }
            )

    resultados.sort(
        key=lambda item: (
            -item["pontuacao"],
            item["enciclopedia"].lower(),
            item["arquivo"].lower()
        )
    )

    return resultados[
        :limite_resultados
    ]


# ==========================================================
# CONTEXTO PARA A NEXUS
# ==========================================================

def contexto_enciclopedia(
    pergunta,
    limite_resultados=5,
    limite_total=12000
):
    """
    Converte os resultados da busca em um contexto
    pronto para ser enviado ao cérebro/LLM da NEXUS.
    """

    resultados = buscar_na_enciclopedia(
        pergunta,
        limite_resultados=limite_resultados
    )

    if not resultados:

        return (
            "Nenhum conhecimento relevante "
            "foi encontrado na enciclopédia local."
        )

    partes = []

    total = 0

    for numero, resultado in enumerate(
        resultados,
        1
    ):

        bloco = (
            f"===== RESULTADO {numero} =====\n"
            f"Enciclopédia: "
            f"{resultado['enciclopedia']}\n"
            f"Arquivo: "
            f"{resultado['arquivo']}\n"
            f"Relevância: "
            f"{resultado['pontuacao']}\n\n"
            f"{resultado['trecho']}"
        )

        if total + len(bloco) > limite_total:
            break

        partes.append(
            bloco
        )

        total += len(bloco)

    return "\n\n".join(
        partes
    )


# ==========================================================
# TESTE DIRETO
# ==========================================================

if __name__ == "__main__":

    print(
        resumo_enciclopedia()
    )

    print(
        "\n"
        "=============================================="
    )

    pergunta_teste = input(
        "\nDigite uma pergunta para pesquisar "
        "na enciclopédia: "
    ).strip()

    if pergunta_teste:

        print(
            "\n"
            "=============================================="
        )

        print(
            "BUSCANDO CONHECIMENTO LOCAL..."
        )

        resultados = buscar_na_enciclopedia(
            pergunta_teste
        )

        if not resultados:

            print(
                "\nNenhum resultado encontrado."
            )

        else:

            for numero, resultado in enumerate(
                resultados,
                1
            ):

                print(
                    "\n"
                    f"[{numero}] "
                    f"Relevância: "
                    f"{resultado['pontuacao']}"
                )

                print(
                    f"Enciclopédia: "
                    f"{resultado['enciclopedia']}"
                )

                print(
                    f"Arquivo: "
                    f"{resultado['arquivo']}"
                )

                print(
                    "\n"
                    f"{resultado['trecho'][:1500]}"
                )

        print(
            "\n"
            "=============================================="
        )

        print(
            "BUSCA CONCLUÍDA."
        )
def normalizar(texto):
    texto = texto.lower()
    texto = texto.replace("_", " ")
    texto = texto.replace("-", " ")
    return texto


def encontrar_enciclopedia(pergunta):
    """
    Identifica qual enciclopédia o usuário está mencionando.
    """

    pergunta_normalizada = normalizar(pergunta)

    candidatas = []

    for pasta in listar_enciclopedias():

        nome = normalizar(pasta.name)

        palavras = [
            palavra
            for palavra in nome.split()
            if len(palavra) >= 3
        ]

        if not palavras:
            continue

        pontos = sum(
            1
            for palavra in palavras
            if palavra in pergunta_normalizada
        )

        if pontos == len(palavras):
            candidatas.append((pontos, pasta))

    if not candidatas:
        return None

    candidatas.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return candidatas[0][1]


def pontuar_arquivo(arquivo, pergunta):
    """
    Calcula a relevância de um arquivo para a pergunta.
    """

    pergunta_normalizada = normalizar(pergunta)

    palavras = [
        palavra
        for palavra in pergunta_normalizada.split()
        if len(palavra) >= 3
    ]

    nome_arquivo = normalizar(str(arquivo))

    texto = ler_arquivo(arquivo)

    if not texto.strip():
        return 0, ""

    texto_normalizado = normalizar(texto)

    pontuacao = 0

    for palavra in palavras:

        if palavra in nome_arquivo:
            pontuacao += 5

        ocorrencias = texto_normalizado.count(palavra)

        if ocorrencias:
            pontuacao += min(ocorrencias, 5)

    return pontuacao, texto


def buscar_conhecimento_local(
    pergunta,
    limite_arquivos=8,
    limite_por_arquivo=6000
):
    """
    Encontra a enciclopédia correta e seleciona
    os arquivos mais relevantes para a pergunta.
    """

    pasta = encontrar_enciclopedia(pergunta)

    if not pasta:
        return {
            "encontrada": False,
            "enciclopedia": None,
            "conteudo": ""
        }

    print(
        f"    Enciclopédia identificada: {pasta.name}"
    )

    candidatos = []

    for arquivo in arquivos_texto(pasta):

        pontuacao, texto = pontuar_arquivo(
            arquivo,
            pergunta
        )

        if texto.strip():
            candidatos.append(
                (
                    pontuacao,
                    arquivo,
                    texto
                )
            )

    candidatos.sort(
        key=lambda item: item[0],
        reverse=True
    )

    selecionados = candidatos[:limite_arquivos]

    partes = []

    for pontuacao, arquivo, texto in selecionados:

        relativo = arquivo.relative_to(pasta)

        partes.append(
            f"""
--- ARQUIVO ---
{relativo}

--- RELEVÂNCIA ---
{pontuacao}

--- CONTEÚDO ---
{texto[:limite_por_arquivo]}
"""
        )

    return {
        "encontrada": True,
        "enciclopedia": pasta.name,
        "conteudo": "\n".join(partes)
    }

