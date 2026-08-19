import os
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
import dashscope
from dashscope.aigc.image_generation import ImageGeneration

BASE = Path(".").resolve()
load_dotenv(dotenv_path=BASE / ".env")

API_KEY = os.getenv("DASHSCOPE_API_KEY")

if not API_KEY:
    raise SystemExit("ERRO: DASHSCOPE_API_KEY não encontrada.")

dashscope.base_http_api_url = (
    "https://dashscope-intl.aliyuncs.com/api/v1"
)

saida = (
    BASE
    / "documentario_anunnaki"
    / "cenas"
    / "capitulo_01"
)

saida.mkdir(parents=True, exist_ok=True)

# ============================================================
# CENA 001 — A TERRA ENTRE DOIS RIOS
# ============================================================

prompt = """
A historically grounded live-action reconstruction of southern
Mesopotamia around 2000 BCE, near the Euphrates River.

SCENE:
Early morning in a real agricultural settlement.

The camera is positioned approximately at human eye level,
following a Mesopotamian farmer walking beside a narrow irrigation
canal.

The farmer carries a rough woven reed basket.

He wears historically plausible simple woven linen or wool clothing
appropriate for an ordinary agricultural worker of the period.
The clothing is worn, dusty, irregular and naturally wrinkled.

Behind him are low mud-brick houses constructed from individually
irregular sun-dried bricks.

The bricks have visible erosion, cracks, chipped edges, dust,
uneven coloration and natural surface variation.

Date palms grow around the settlement.

Beyond the fields, the Euphrates is visible in the distance.

Small wooden boats travel slowly along the river.

Cultivated fields show realistic irrigation channels and crops
appropriate to ancient Mesopotamia.

The ground is uneven and dusty, with footprints, small stones,
broken pieces of vegetation and naturally scattered debris.

PEOPLE:
Natural human anatomy.
Realistic facial proportions.
Natural skin pores.
Fine wrinkles.
Sun exposure.
Dust on skin and clothing.
No perfect faces.
No beauty-model appearance.
No modern hairstyles.
No modern clothing.

ARCHITECTURE:
Historically plausible southern Mesopotamian mud-brick construction.
Irregular walls.
Uneven brick courses.
Natural erosion.
No modern construction techniques.

MATERIALS:
Physically believable mud brick.
Natural reed fibers.
Weathered wood.
Rough woven fabric.
Natural skin.
Natural soil.
Natural water.

LIGHT:
Real early-morning sunlight.
Physically plausible indirect illumination.
Soft directional shadows.
Natural atmospheric scattering.
Subtle dust suspended in the air.
Warm sunlight without excessive orange color.
Natural exposure.

CAMERA:
Professional full-frame cinema camera.
35mm lens.
Eye-level documentary perspective.
f/4 aperture.
Natural optical depth of field.
Realistic focus falloff.
1/48 cinematic shutter characteristics.
Subtle cinematic motion characteristics.

IMAGE CHARACTER:
The result must look like an actual photograph or frame from
a high-budget historical documentary filmed on location.

NOT concept art.
NOT an illustration.
NOT a painting.
NOT a fantasy image.
NOT a videogame render.
NOT a 3D demonstration.

Extremely detailed physical textures.
Fine brick surface detail.
Fine fabric fibers.
Natural skin texture.
Realistic hair.
Natural dust.
Realistic water.
Natural atmospheric perspective.

Avoid:
plastic skin,
perfect symmetry,
perfectly clean clothing,
perfectly straight walls,
identical bricks,
artificial HDR,
excessive sharpening,
excessive saturation,
fantasy architecture,
modern objects,
modern clothing,
electricity,
cars,
roads,
modern tools,
aliens,
spaceships,
text,
letters,
logos,
watermarks.

COMPOSITION:
16:9 cinematic landscape.
Strong environmental depth.
Far background naturally softened by atmospheric perspective.
Subject positioned naturally within the environment.
No artificial studio appearance.

FINAL OUTPUT:
3840 x 2160.
Native 4K production image.
PNG.
"""

print("=" * 60)
print("NEXUS_AI — REALISM ENGINE V2")
print("=" * 60)
print("CENA: 001")
print("CAPÍTULO: A TERRA ENTRE DOIS RIOS")
print("MODELO: wan2.7-image-pro")
print("RESOLUÇÃO: 3840 × 2160")
print()
print("Gerando reconstrução histórica...")
print()

message = {
    "role": "user",
    "content": [
        {
            "text": prompt
        }
    ]
}

response = ImageGeneration.call(
    api_key=API_KEY,
    model="wan2.7-image-pro",
    messages=[message],
    size="3840*2160",
)

print("Status:", response.status_code)

if response.status_code != 200:
    print()
    print("ERRO DA API:")
    print(response)
    raise SystemExit(1)

content = response.output.choices[0].message.content

imagem_url = None

for item in content:
    if isinstance(item, dict) and item.get("type") == "image":
        imagem_url = item.get("image")
        break

if not imagem_url:
    print("URL da imagem não encontrada.")
    print(response)
    raise SystemExit(1)

arquivo = saida / "cena_001_v2_4k.png"

print("Imagem gerada.")
print("Baixando...")

urllib.request.urlretrieve(imagem_url, arquivo)

print()
print("=" * 60)
print("CENA CONCLUÍDA")
print("=" * 60)
print("Arquivo:", arquivo)
print("Tamanho:", arquivo.stat().st_size, "bytes")
