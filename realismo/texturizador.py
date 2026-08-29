from __future__ import annotations

import os
from pathlib import Path

import fal_client
from dotenv import load_dotenv


BASE = Path(__file__).resolve().parent.parent

load_dotenv(BASE / ".env")

FAL_KEY = os.getenv("FAL_KEY")


def texturizar(
    imagem: str | Path,
    instrucao: str,
) -> Path:
    """
    Envia uma imagem existente para o FLUX.2 [dev]
    e retorna uma versão refinada.
    """

    if not FAL_KEY:
        raise RuntimeError(
            "FAL_KEY não encontrada no arquivo .env"
        )

    imagem = Path(imagem)

    if not imagem.exists():
        raise FileNotFoundError(
            f"Imagem não encontrada: {imagem}"
        )

    os.environ["FAL_KEY"] = FAL_KEY

    print("→ NEXUS Realism Engine")
    print("→ Enviando imagem para FLUX.2 [dev]...")

    imagem_url = fal_client.upload_file(
        str(imagem)
    )

    resultado = fal_client.subscribe(
        "fal-ai/flux-2/edit",
        arguments={
            "prompt": instrucao,
            "image_urls": [imagem_url],
            "guidance_scale": 2.5,
            "num_inference_steps": 28,
            "image_size": {
                "width": 2016,
                "height": 1134,
            },
            "num_images": 1,
            "acceleration": "regular",
            "enable_prompt_expansion": True,
            "enable_safety_checker": True,
            "output_format": "png",
        },
    )

    imagens = resultado.get("images", [])

    if not imagens:
        raise RuntimeError(
            "FLUX.2 não retornou uma imagem."
        )

    url = imagens[0]["url"]

    destino = (
        imagem.parent
        / f"{imagem.stem}_realismo.png"
    )

    print("→ Baixando imagem refinada...")

    fal_client.download_file(
        url,
        str(destino),
    )

    print(f"→ Imagem final: {destino}")

    return destino


if __name__ == "__main__":

    imagem_teste = (
        BASE
        / "documentario_anunnaki"
        / "cenas"
        / "nexus_imagem_20260828_005930_566528.png"
    )

    instrucao = (
        "Preserve a composição, enquadramento, personagens, roupas "
        "e cenário da imagem original. Faça apenas um refinamento "
        "fotográfico de alto realismo. A imagem final deve parecer "
        "uma fotografia profissional real capturada por uma câmera "
        "full-frame. Melhore textura natural da pele, poros sutis, "
        "microdetalhes, fios individuais de cabelo, textura real "
        "dos tecidos, materiais, iluminação física, sombras naturais, "
        "reflexos, profundidade de campo e detalhes ambientais. "
        "Preserve a estrutura original da imagem e não altere "
        "desnecessariamente os personagens ou a composição. "
        "Remova aparência de imagem gerada por computador, pele "
        "plástica, aparência de boneca, cartoon, anime, desenho, "
        "pintura, ilustração ou CGI."
    )

    texturizar(
        imagem_teste,
        instrucao,
    )