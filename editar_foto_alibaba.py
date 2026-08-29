from __future__ import annotations

import os
import sys
import urllib.request
from pathlib import Path

import dashscope
from dotenv import load_dotenv
from dashscope.aigc.image_generation import ImageGeneration
from dashscope.api_entities.dashscope_response import Message


BASE = Path(__file__).resolve().parent

load_dotenv(BASE / ".env")

API_KEY = os.getenv("DASHSCOPE_API_KEY")

if not API_KEY:
    raise SystemExit(
        "ERRO: DASHSCOPE_API_KEY não encontrada no .env"
    )

dashscope.api_key = API_KEY

dashscope.base_http_api_url = os.getenv(
    "DASHSCOPE_API_HOST",
    "https://ws-9sgwnb9zxsnye14f.ap-southeast-1.maas.aliyuncs.com/api/v1",
)

foto = Path(
    r"C:\Users\washi\Downloads\Washington em casa.jpg"
)

if not foto.exists():
    raise SystemExit(
        f"ERRO: foto não encontrada:\n{foto}"
    )

saida = (
    BASE
    / "documentario_anunnaki"
    / "cenas"
    / "washington_editado.png"
)

saida.parent.mkdir(
    parents=True,
    exist_ok=True,
)

# Arquivo local no formato aceito pelo Wan 2.7.
imagem_local = foto.as_uri()

prompt = """
Preserve fielmente a pessoa da fotografia original,
incluindo rosto, identidade visual, cabelo e características faciais.

Transforme a cena em uma fotografia cinematográfica extremamente
realista, com aparência de fotografia profissional capturada por
uma câmera full-frame.

Coloque a pessoa em uma praia tropical ao pôr do sol.
Mantenha a pessoa como personagem principal e claramente visível.

Iluminação natural de fim de tarde, sombras fisicamente corretas,
pele com textura natural, cabelo realista, roupas com textura real,
reflexos naturais e profundidade de campo fotográfica.

Não transforme a pessoa em outra pessoa.
Não altere desnecessariamente o rosto.
Preserve a identidade da pessoa original.
"""

message = Message(
    role="user",
    content=[
        {
            "text": prompt
        },
        {
            "image": imagem_local
        },
    ],
)

print("=" * 60)
print("NEXUS_AI — TESTE DE EDIÇÃO ALIBABA")
print("=" * 60)
print()
print("Foto:", foto)
print("Modelo: wan2.7-image-pro")
print("Modo: image editing")
print("Saída: 2K")
print()
print("Enviando foto para Alibaba...")
print()

response = ImageGeneration.call(
    model="wan2.7-image-pro",
    api_key=API_KEY,
    messages=[message],
    watermark=False,
    n=1,
    size="2K",
)

print("Status:", response.status_code)

if response.status_code != 200:
    print()
    print("ERRO DA API:")
    print(response)
    sys.exit(1)

try:
    content = (
        response.output
        .choices[0]
        .message
        .content
    )
except Exception as erro:
    print("Erro lendo resposta:", erro)
    print(response)
    sys.exit(1)

imagem_url = None

for item in content:
    if (
        isinstance(item, dict)
        and item.get("type") == "image"
    ):
        imagem_url = item.get("image")
        break

if not imagem_url:
    print("Alibaba não retornou imagem.")
    print(response)
    sys.exit(1)

print("Imagem editada recebida.")
print("Baixando...")

urllib.request.urlretrieve(
    imagem_url,
    saida,
)

print()
print("=" * 60)
print("CONCLUÍDO")
print("=" * 60)
print("Arquivo:", saida)
print("=" * 60)