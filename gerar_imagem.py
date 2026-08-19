import os
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
import dashscope

from dashscope.aigc.image_generation import ImageGeneration
from dashscope.api_entities.dashscope_response import Message

from documentario_anunnaki.realism.realism_engine import (
    NEXUSRealismEngine
)

# ============================================================
# NEXUS_AI — GERADOR CINEMATOGRÁFICO
# REALISM ENGINE v1
# ============================================================

BASE = Path(".").resolve()

load_dotenv(dotenv_path=BASE / ".env")

API_KEY = os.getenv("DASHSCOPE_API_KEY")

if not API_KEY:
    raise SystemExit(
        "ERRO: DASHSCOPE_API_KEY não carregada."
    )

dashscope.base_http_api_url = (
    "https://dashscope-intl.aliyuncs.com/api/v1"
)

# ============================================================
# DIRETÓRIO
# ============================================================

saida = (
    BASE
    / "documentario_anunnaki"
    / "cenas"
    / "capitulo_01"
)

saida.mkdir(parents=True, exist_ok=True)

# ============================================================
# REALISM ENGINE
# ============================================================

engine = NEXUSRealismEngine()

cena = """
Ancient Mesopotamian agricultural settlement near the Euphrates,
approximately 2000 BCE.

A single Mesopotamian farmer walks beside a narrow irrigation canal
carrying a woven basket.

The farmer is the main subject.

He wears historically plausible ancient Mesopotamian clothing made
from natural wool or linen.

His clothing is worn and slightly dusty.

His skin, hair, hands and face are completely natural and realistic.

Behind him are modest mud-brick agricultural buildings.

The buildings show irregular handmade bricks, erosion, cracks and
natural weathering.

Date palms and cultivated fields extend toward the Euphrates.

A small wooden boat is visible far away on the river.

The camera is positioned approximately 1.6 meters above the ground.

The camera follows the farmer from a natural documentary perspective.

The sun has just risen.

Warm sunlight illuminates the farmer from the side.

Long natural shadows extend across the ground.

Fine dust particles are visible in the sunlight.

The scene must look like authentic live-action footage from a
historical documentary filmed in ancient Mesopotamia.

The composition should feel observational and realistic rather than
epic or fantastical.
"""

prompt = engine.build_prompt(cena)

# ============================================================
# GERAÇÃO
# ============================================================

print("=" * 60)
print("NEXUS_AI — REALISM ENGINE v1")
print("=" * 60)
print()
print("Modelo: wan2.7-image-pro")
print("Resolução de produção: 3840x2160 (4K)")
print()
print("Gerando reconstrução histórica...")
print()

message = Message(
    role="user",
    content=[
        {
            "text": prompt
        }
    ]
)

response = ImageGeneration.call(
    api_key=API_KEY,
    model="wan2.7-image-pro",
    messages=[message],
    size="3840*2160",
)

print("Status:", response.status_code)

if response.status_code != 200:
    print()
    print("=" * 60)
    print("ERRO DA API")
    print("=" * 60)
    print(response)
    raise SystemExit(1)

print()
print("Resposta recebida.")

try:
    content = response.output.choices[0].message.content

except Exception:
    print("Erro ao acessar conteúdo da resposta.")
    print(response)
    raise SystemExit(1)

imagem_url = None

for item in content:

    if isinstance(item, dict) and item.get("type") == "image":

        imagem_url = item.get("image")

        break

if not imagem_url:

    print("A API respondeu, mas nenhuma imagem foi encontrada.")

    print(response)

    raise SystemExit(1)

arquivo = (
    saida
    / "cena_001_realism_engine.png"
)

print("Imagem gerada!")

print("Baixando...")

urllib.request.urlretrieve(
    imagem_url,
    arquivo
)

print()
print("=" * 60)
print("CENA CONCLUÍDA")
print("=" * 60)
print("Arquivo:", arquivo)
print(
    "Tamanho:",
    arquivo.stat().st_size,
    "bytes"
)
print("=" * 60)
