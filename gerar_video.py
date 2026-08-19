import os
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
import dashscope
from dashscope import VideoSynthesis

# ============================================================
# NEXUS_AI — WAN 2.7 IMAGE → VIDEO
# ============================================================

BASE = Path(__file__).resolve().parent

load_dotenv(dotenv_path=BASE / ".env")

API_KEY = os.getenv("DASHSCOPE_API_KEY")

if not API_KEY:
    raise SystemExit("ERRO: DASHSCOPE_API_KEY não carregada.")

# Endpoint internacional
dashscope.base_http_api_url = (
    "https://dashscope-intl.aliyuncs.com/api/v1"
)

imagem = (
    BASE
    / "documentario_anunnaki"
    / "cenas"
    / "capitulo_01"
    / "cena_001_realism_engine.png"
)

saida = (
    BASE
    / "documentario_anunnaki"
    / "cenas"
    / "capitulo_01"
)

saida.mkdir(parents=True, exist_ok=True)

if not imagem.exists():
    raise SystemExit(
        f"ERRO: imagem não encontrada:\n{imagem}"
    )

# ------------------------------------------------------------
# Prompt cinematográfico
# ------------------------------------------------------------

prompt = """
Ultra-photorealistic live-action historical documentary footage
of ancient Mesopotamia around 2000 BCE.

The scene begins beside an irrigation canal near the Euphrates.

A Mesopotamian farmer walks naturally beside the canal carrying
a woven basket.

The camera performs a very slow realistic cinematic tracking
movement at approximately human eye level.

The farmer walks naturally with physically plausible human
movement.

His worn ancient clothing reacts subtly to the breeze.

Date palm leaves move gently in the wind.

Water flows naturally through the irrigation canal.

Fine dust particles move through the warm morning sunlight.

Distant farmers and workers move naturally in the background.

Ancient mud-brick houses remain historically accurate, with
irregular bricks, cracks, erosion, dust and weathering.

Natural sunlight.
Physically plausible shadows.
Natural atmospheric perspective.
Realistic skin.
Realistic hair.
Realistic fabric.
Realistic environmental motion.

The footage must resemble a real historical documentary filmed
with a professional cinema camera.

Photorealistic live-action.
Natural optical depth of field.
Subtle cinematic camera movement.
Physically believable motion.

NOT CGI.
NOT concept art.
NOT illustration.
NOT painting.
NOT fantasy.
NOT video game graphics.

No aliens.
No futuristic objects.
No modern objects.
No modern clothing.
No text.
No letters.
No watermark.
"""

print("=" * 60)
print("NEXUS_AI — WAN 2.7 IMAGE → VIDEO")
print("=" * 60)
print()
print("Modelo: wan2.7-i2v-2026-04-25")
print("Entrada: imagem 4K")
print("Saída: vídeo 720P")
print("Duração: 10 segundos")
print()
print("Imagem:")
print(imagem)
print()

# ------------------------------------------------------------
# IMPORTANTE:
# Wan 2.7 recebe a imagem através de media
# ------------------------------------------------------------

media = [
    {
        "type": "first_frame",
        "url": "file://" + str(imagem.resolve()),
    }
]

print("Enviando primeira cena para a Alibaba...")
print()

response = VideoSynthesis.call(
    api_key=API_KEY,
    model="wan2.7-i2v-2026-04-25",
    prompt=prompt,
    media=media,
    duration=10,
    resolution="720P",
    watermark=False,
)

print("Status:", response.status_code)
print()

if response.status_code != 200:
    print("=" * 60)
    print("ERRO DA API")
    print("=" * 60)
    print(response)
    raise SystemExit(1)

print("Resposta recebida.")
print()
print(response)

# ------------------------------------------------------------
# Recuperar URL
# ------------------------------------------------------------

video_url = None

try:
    video_url = response.output.video_url
except Exception:
    pass

if not video_url:
    print()
    print("=" * 60)
    print("A tarefa não retornou vídeo.")
    print("=" * 60)
    print(response)
    raise SystemExit(1)

arquivo = (
    saida
    / "cena_001_mesopotamia.mp4"
)

print()
print("Vídeo gerado!")
print("Baixando vídeo...")
print()

urllib.request.urlretrieve(video_url, arquivo)

print("=" * 60)
print("CENA 001 CONCLUÍDA!")
print("=" * 60)
print("Arquivo:", arquivo)
print("Tamanho:", arquivo.stat().st_size, "bytes")
print("=" * 60)
