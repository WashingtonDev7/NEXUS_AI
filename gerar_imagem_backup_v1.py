import os
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
import dashscope
from dashscope.aigc.image_generation import ImageGeneration
from dashscope.api_entities.dashscope_response import Message

# ============================================================
# NEXUS_AI — GERADOR DE IMAGENS
# Alibaba Cloud / DashScope Internacional
# ============================================================

BASE = Path(".").resolve()

load_dotenv(dotenv_path=BASE / ".env")

API_KEY = os.getenv("DASHSCOPE_API_KEY")

if not API_KEY:
    raise SystemExit("ERRO: DASHSCOPE_API_KEY não carregada.")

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

prompt = """
Ultra-photorealistic live-action documentary reconstruction of ancient
Mesopotamia, approximately 2000 BCE.

This must look like a real historical film shot with a professional
cinema camera, NOT an illustration, NOT a painting, NOT concept art,
NOT a fantasy artwork, NOT a video game.

Scene: a real ancient Mesopotamian settlement located between the
Tigris and Euphrates rivers during early morning.

A large historically plausible mud-brick city in the distance.
Authentic sun-dried mud-brick walls, primitive wooden structures,
narrow dusty streets, irrigation canals and cultivated fields.

Real ancient Mesopotamian people walking and working naturally:
farmers carrying baskets, workers transporting clay bricks,
merchants near the river, women wearing historically plausible
linen and wool garments, men wearing historically plausible ancient
Mesopotamian clothing.

Human faces must look completely natural and realistic.
Natural skin texture, pores, wrinkles, realistic eyes, realistic hair,
realistic hands and anatomically correct human bodies.

In the background, a historically plausible stepped Mesopotamian
ziggurat constructed from mud bricks rises above the city.

The environment must feel physically real:
dust floating in the air, footprints in dry soil, weathered bricks,
natural imperfections, realistic shadows, atmospheric haze,
subtle sunlight reflecting from the river.

Natural sunrise lighting.
Physically realistic global illumination.
Realistic materials and textures.
Natural color grading.
Subtle cinematic depth of field.

Shot as if captured by a modern professional documentary crew
using a full-frame cinema camera and a high-quality 35mm lens.

Eye-level camera position.
Realistic perspective.
Natural lens characteristics.
Moderate depth of field.
Documentary photography aesthetic.
Extremely detailed photographic textures.
Photorealism.
Live-action realism.
8K photographic quality.

The scene should look like an expensive archaeological documentary
recreating ancient Mesopotamia with real actors and practical sets.

No illustration.
No painting.
No digital art.
No concept art.
No cartoon.
No anime.
No fantasy.
No exaggerated architecture.
No futuristic elements.
No extraterrestrials.
No modern objects.
No modern clothing.
No modern buildings.
No text.
No letters.
No subtitles.
No watermark.

16:9 widescreen cinematic composition.
"""


print("========================================")
print("NEXUS_AI — GERAÇÃO DE IMAGEM")
print("========================================")
print("Modelo: wan2.7-image-pro")
print("Região: Internacional / Singapura")
print("Gerando cena 01...")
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
    size="1280*720",
)

print("Status:", response.status_code)

if response.status_code != 200:
    print()
    print("========================================")
    print("ERRO DA API")
    print("========================================")
    print(response)
    raise SystemExit(1)

print()
print("Resposta recebida.")

try:
    content = response.output.choices[0].message.content
except Exception as e:
    print("Não foi possível localizar a imagem na resposta.")
    print(response)
    raise SystemExit(1)

imagem_url = None

for item in content:
    if isinstance(item, dict) and item.get("type") == "image":
        imagem_url = item.get("image")
        break

if not imagem_url:
    print("A API respondeu, mas não encontramos a URL da imagem.")
    print(response)
    raise SystemExit(1)

arquivo = saida / "cena_001_mesopotamia.png"

print("Imagem gerada!")
print("Baixando imagem...")

urllib.request.urlretrieve(imagem_url, arquivo)

print()
print("========================================")
print("CENA CONCLUÍDA!")
print("========================================")
print("Arquivo:", arquivo)
print("Tamanho:", arquivo.stat().st_size, "bytes")
print("========================================")
