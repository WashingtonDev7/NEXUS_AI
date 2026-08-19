import asyncio
import re
import struct
import wave
from pathlib import Path
import websockets

# ==============================
# CONFIGURAÇÃO
# ==============================

BASE = Path("documentario_anunnaki")
ENTRADA = BASE / "narracao_v2"
SAIDA = BASE / "narracao_final"

env = Path(".env").read_text(encoding="utf-8")
m = re.search(r'^DASHSCOPE_API_KEY=(.*)$', env, re.M)

if not m or not m.group(1).strip():
    raise SystemExit("DASHSCOPE_API_KEY não encontrada.")

API_KEY = m.group(1).strip()

VOICE_ID = Path(
    "voz_fernando/voice_id_realtime.txt"
).read_text(encoding="utf-8").strip()

MODEL = "qwen3-tts-vc-realtime-2026-01-15"

URL = "wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-vc-realtime-2026-01-15"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}"
}

# ==============================
# TTS
# ==============================

async def gerar(bloco_numero):

    txt = ENTRADA / f"bloco_{bloco_numero:03d}.txt"
    wav = SAIDA / f"parte_{bloco_numero:02d}.wav"

    texto = txt.read_text(encoding="utf-8").strip()

    print()
    print("========================================")
    print(f"BLOCO {bloco_numero:02d}")
    print("========================================")
    print("Palavras:", len(texto.split()))
    print("Conectando...")

    audio_chunks = []

    async with websockets.connect(
        URL,
        additional_headers=HEADERS,
        max_size=None
    ) as ws:

        # Recebe session.created
        msg = await ws.recv()

        if isinstance(msg, bytes):
            msg = msg.decode()

        print("Servidor:", msg[:200])

        # Configura sessão
        await ws.send(
            __import__("json").dumps({
                "type": "session.update",
                "session": {
                    "modalities": ["text", "audio"],
                    "voice": VOICE_ID,
                    "model": MODEL,
                    "output_audio_format": "pcm"
                }
            })
        )

        print("Sessão configurada.")

        # Envia texto
        await ws.send(
            __import__("json").dumps({
                "type": "input_text_buffer.append",
                "text": texto
            })
        )

        print("Texto enviado.")

        await ws.send(
            __import__("json").dumps({
                "type": "input_text_buffer.commit"
            })
        )

        print("Síntese iniciada...")

        while True:

            msg = await ws.recv()

            if isinstance(msg, bytes):
                continue

            evento = __import__("json").loads(msg)

            tipo = evento.get("type", "")

            if tipo == "response.audio.delta":

                delta = evento.get("delta")

                if delta:
                    import base64
                    audio_chunks.append(
                        base64.b64decode(delta)
                    )

            elif tipo == "response.audio.done":
                print("Áudio concluído.")

            elif tipo == "response.done":
                print("Resposta concluída.")
                break

            elif tipo == "error":
                print("ERRO:", evento)
                raise RuntimeError(
                    f"Falha no bloco {bloco_numero}"
                )

    audio = b"".join(audio_chunks)

    if not audio:
        raise RuntimeError(
            f"Nenhum áudio recebido no bloco {bloco_numero}"
        )

    # PCM 24 kHz / 16-bit / mono
    with wave.open(str(wav), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(24000)
        f.writeframes(audio)

    print("OK →", wav)
    print("Áudio recebido:", len(audio), "bytes")


# ==============================
# EXECUÇÃO
# ==============================

async def main():

    print("========================================")
    print("NEXUS_AI — NARRAÇÃO REALTIME")
    print("========================================")
    print("Voz:", VOICE_ID)
    print("Modelo:", MODEL)
    print("Blocos: 07 → 14")
    print()

    for numero in range(7, 15):

        wav = SAIDA / f"parte_{numero:02d}.wav"

        if wav.exists() and wav.stat().st_size > 10000:
            print(f"Já existe → {wav}")
            continue

        await gerar(numero)

        # Pequena pausa entre chamadas
        await asyncio.sleep(1)

    print()
    print("========================================")
    print("07 → 14 CONCLUÍDOS")
    print("========================================")


asyncio.run(main())
