from pathlib import Path
import json
import re
from datetime import datetime

BASE = Path(r"F:\NEXUS\NEXUS_AI")
ENCICLOPEDIA = BASE / "enciclopedia_ferramentas"
SAIDA = BASE / "conhecimento" / "aprendizado_enciclopedias"

SAIDA.mkdir(parents=True, exist_ok=True)


def limpar_texto(texto: str) -> str:
    texto = texto.replace("\x00", " ")
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def encontrar_arquivos(pasta: Path):
    extensoes = {
        ".md", ".txt", ".rst", ".py", ".json",
        ".yaml", ".yml", ".toml"
    }

    arquivos = []

    for arquivo in pasta.rglob("*"):
        if not arquivo.is_file():
            continue

        if arquivo.suffix.lower() not in extensoes:
            continue

        # Evita lixo pesado e arquivos enormes individuais.
        try:
            tamanho = arquivo.stat().st_size
        except OSError:
            continue

        if tamanho > 2_000_000:
            continue

        arquivos.append(arquivo)

    return arquivos


def ler_enciclopedia(pasta: Path):
    partes = []
    arquivos_lidos = 0
    caracteres = 0

    for arquivo in encontrar_arquivos(pasta):

        try:
            texto = arquivo.read_text(
                encoding="utf-8",
                errors="ignore"
            )
        except Exception:
            continue

        texto = limpar_texto(texto)

        if not texto:
            continue

        # Mantemos a origem para a NEXUS saber de onde veio.
        bloco = (
            f"\n\n[ARQUIVO: {arquivo.relative_to(pasta)}]\n"
            f"{texto}"
        )

        partes.append(bloco)
        arquivos_lidos += 1
        caracteres += len(texto)

    return {
        "nome": pasta.name,
        "arquivos_lidos": arquivos_lidos,
        "caracteres": caracteres,
        "conteudo": "".join(partes)
    }


def dividir_em_blocos(texto: str, tamanho=12000):
    blocos = []

    inicio = 0

    while inicio < len(texto):
        fim = min(
            inicio + tamanho,
            len(texto)
        )

        bloco = texto[inicio:fim]

        # Tenta terminar em uma quebra de espaço.
        if fim < len(texto):
            ultimo_espaco = bloco.rfind(" ")

            if ultimo_espaco > tamanho * 0.7:
                fim = inicio + ultimo_espaco
                bloco = texto[inicio:fim]

        blocos.append(bloco.strip())
        inicio = fim

    return [b for b in blocos if b]


def criar_registro(nome, dados):
    blocos = dividir_em_blocos(
        dados["conteudo"]
    )

    return {
        "enciclopedia": nome,
        "data_leitura": datetime.now().isoformat(),
        "arquivos_lidos": dados["arquivos_lidos"],
        "caracteres_lidos": dados["caracteres"],
        "blocos": len(blocos),

        # IMPORTANTE:
        # Ainda NÃO afirmamos que a NEXUS aprendeu.
        "status": "lido_para_analise",

        "compreensao": None,
        "conhecimento": [],
        "lacunas": [],
        "evidencias": [],

        "blocos_conteudo": blocos
    }


def analisar_enciclopedia(nome: str):
    pasta = ENCICLOPEDIA / nome

    if not pasta.exists():
        raise FileNotFoundError(
            f"Enciclopédia não encontrada: {pasta}"
        )

    print(f"Lendo: {nome}")

    dados = ler_enciclopedia(pasta)

    registro = criar_registro(
        nome,
        dados
    )

    destino = SAIDA / f"{nome}.json"

    with destino.open(
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            registro,
            arquivo,
            ensure_ascii=False,
            indent=2
        )

    print(
        f"OK: {nome} | "
        f"{dados['arquivos_lidos']} arquivos | "
        f"{dados['caracteres']} caracteres | "
        f"{registro['blocos']} blocos"
    )

    return registro


def preparar_todas():
    pastas = sorted(
        p for p in ENCICLOPEDIA.iterdir()
        if p.is_dir()
    )

    total = len(pastas)

    print(
        f"Encontradas {total} enciclopédias."
    )

    for indice, pasta in enumerate(
        pastas,
        1
    ):

        print(
            f"\n[{indice}/{total}] "
            f"{pasta.name}"
        )

        try:
            analisar_enciclopedia(
                pasta.name
            )

        except Exception as erro:

            print(
                f"ERRO em {pasta.name}: {erro}"
            )


if __name__ == "__main__":
    preparar_todas()
