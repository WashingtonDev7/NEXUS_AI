"""
gerar_imagem.py
================
Gera a imagem BASE usando a API do Alibaba Cloud (DashScope / Wan 2.7).

A imagem gerada pode seguir para o NEXUS Realism Engine
(texturização/refino) em uma etapa posterior.

Requisitos:
    pip install dashscope requests python-dotenv

Configuração:
    No PowerShell:
        $env:DASHSCOPE_API_KEY = "sua_chave_aqui"

    Ou use o arquivo .env na pasta do projeto.

Uso:
    python gerar_imagem.py "descrição da imagem" saida.png

    Para wallpaper 4K 16:9:
    python gerar_imagem.py "descrição da imagem" saida.png --size 4K
"""

import os
import sys
import argparse
import requests
from pathlib import Path

try:
    import dashscope
    from dashscope import ImageSynthesis
except ImportError:
    print("ERRO: biblioteca 'dashscope' não encontrada.")
    print(
        "Instale com: pip install dashscope requests python-dotenv"
    )
    sys.exit(1)


# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------

# Presets para o Wan 2.7 Image Pro.
#
# Para o nosso objetivo de wallpaper:
# 4K = 4096 x 2304 (16:9)
#
# A API do Wan 2.7 Image Pro suporta até 4K em text-to-image.
SIZE_PRESETS = {
    "1K": "1024*1024",
    "2K": "2048*1152",
    "4K": "4096*2304",

    "1:1": "1024*1024",
    "16:9": "4096*2304",
    "9:16": "2304*4096",
    "4:3": "4096*3072",
    "3:4": "3072*4096",
}

DEFAULT_MODEL = "wan2.7-image-pro"


# ---------------------------------------------------------------------------
# Ambiente
# ---------------------------------------------------------------------------

def carregar_env():
    """
    Carrega variáveis do arquivo .env local, se existir.

    Variáveis como DASHSCOPE_API_KEY não sobrescrevem
    valores que já estejam definidos no ambiente.
    """

    env_path = Path(__file__).parent / ".env"

    if not env_path.exists():
        return

    for linha in env_path.read_text(
        encoding="utf-8"
    ).splitlines():

        linha = linha.strip()

        if (
            not linha
            or linha.startswith("#")
            or "=" not in linha
        ):
            continue

        chave, valor = linha.split(
            "=",
            1,
        )

        os.environ.setdefault(
            chave.strip(),
            valor.strip().strip('"').strip("'"),
        )


# ---------------------------------------------------------------------------
# Geração
# ---------------------------------------------------------------------------

def gerar_imagem(
    prompt: str,
    arquivo_saida: str,
    size: str = "4K",
    model: str = DEFAULT_MODEL,
    negative_prompt: str = "",
):
    """
    Chama a API DashScope/Wan 2.7 e salva a imagem em disco.
    """

    api_key = os.environ.get(
        "DASHSCOPE_API_KEY"
    )

    if not api_key:
        print(
            "ERRO: variável DASHSCOPE_API_KEY "
            "não definida."
        )

        print(
            'Defina com: '
            '$env:DASHSCOPE_API_KEY = "sua_chave"'
        )

        sys.exit(1)

    dashscope.api_key = api_key

    tamanho_real = SIZE_PRESETS.get(
        size,
        size,
    )

    print(
        f"[1/3] Enviando prompt para "
        f"{model}..."
    )

    print(
        f"      Tamanho solicitado: "
        f"{tamanho_real}"
    )

    print(
        f"      Prompt: {prompt}"
    )

    # ------------------------------------------------------------------
    # Observação:
    #
    # O Wan 2.7 Image Pro suporta prompt de texto.
    # Não forçamos um prompt negativo aqui.
    # Se você precisar de controle por negative prompt,
    # o qwen-image-2.0-pro é uma alternativa da Alibaba
    # indicada para esse caso.
    # ------------------------------------------------------------------

    resposta = ImageSynthesis.call(
        model=model,
        prompt=prompt,
        n=1,
        size=tamanho_real,
    )

    if resposta.status_code != 200:
        print(
            f"ERRO na API: "
            f"{resposta.status_code} - "
            f"{resposta.message}"
        )
        sys.exit(1)

    resultados = resposta.output.results

    if not resultados:
        print(
            "ERRO: a API não retornou nenhuma imagem."
        )
        sys.exit(1)

    url_imagem = resultados[0].url

    print(
        "[2/3] Imagem gerada."
    )

    print(
        f"      Baixando de: {url_imagem}"
    )

    download = requests.get(
        url_imagem,
        timeout=60,
    )

    download.raise_for_status()

    caminho_saida = Path(
        arquivo_saida
    )

    caminho_saida.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    caminho_saida.write_bytes(
        download.content
    )

    print(
        f"[3/3] Salvo em: "
        f"{caminho_saida.resolve()}"
    )

    print(
        "      Resolução solicitada: "
        f"{tamanho_real}"
    )

    return str(
        caminho_saida.resolve()
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Gera imagem base via "
            "Alibaba DashScope / Wan 2.7"
        )
    )

    parser.add_argument(
        "prompt",
        help="Descrição da imagem a gerar",
    )

    parser.add_argument(
        "saida",
        help=(
            "Caminho do arquivo de saída "
            "(ex: base.png)"
        ),
    )

    parser.add_argument(
        "--size",
        default="4K",
        help=(
            "Preset: 1K, 2K, 4K, 1:1, "
            "16:9, 9:16, 4:3, 3:4 "
            "(padrão: 4K)"
        ),
    )

    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=(
            "Modelo DashScope "
            f"(padrão: {DEFAULT_MODEL})"
        ),
    )

    parser.add_argument(
        "--negative",
        default="",
        help=(
            "Mantido por compatibilidade "
            "com o pipeline."
        ),
    )

    args = parser.parse_args()

    carregar_env()

    gerar_imagem(
        args.prompt,
        args.saida,
        size=args.size,
        model=args.model,
        negative_prompt=args.negative,
    )


if __name__ == "__main__":
    main()