import asyncio
import base64
import json
import re
import wave
from pathlib import Path

import websockets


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

TEXTO = (
    ENTRADA / "bloco_007.txt"
).read_text(encoding="utf-8").strip()

SAIDA_WAV = (
    SAIDA / "parte_07_teste.wav"
)


async def main():

    print("========================================")
    print("NEXUS_AI — TESTE TTS VC REALTIME")
    print("========================================")
    print("Modelo:", MODEL)
    print("Voz:", VOICE_ID)
    print("Bloco: 007")
    print("Palavras:", len(TEXTO.split()))
    print()
    print("Conectando...")

    audio_chunks = []

    async with websockets.connect(
        URL,
        additional_headers=HEADERS,
        max_size=None
    ) as ws:

        # Primeira mensagem do servidor
        msg = await ws.recv()

        if isinstance(msg, bytes):
            msg = msg.decode()

        evento = json.loads(msg)

        print("Servidor:", evento.get("type"))

        if evento.get("type") == "error":
            print(json.dumps(evento, indent=2, ensure_ascii=False))
            raise SystemExit("Servidor retornou erro na conexão.")

        # Configuração correta da sessão TTS
        await ws.send(json.dumps({
            "type": "session.update",
            "session": {
                "voice": VOICE_ID,
                "language_type": "Portuguese",
                "response_format": "pcm"
            }
        }))

        print("Sessão configurada.")
        print("Enviando texto...")

        await ws.send(json.dumps({
            "type": "input_text_buffer.append",
            "text": TEXTO
        }))

        print("Texto enviado.")

        await ws.send(json.dumps({
            "type": "input_text_buffer.commit"
        }))

        print("Síntese iniciada...")

        while True:

            msg = await ws.recv()

            if isinstance(msg, bytes):
                audio_chunks.append(msg)
                continue

            evento = json.loads(msg)
            tipo = evento.get("type", "")

            print("Evento:", tipo)

            if tipo == "response.audio.delta":

                delta = evento.get("delta")

                if delta:
                    audio_chunks.append(
                        base64.b64decode(delta)
                    )

            elif tipo == "response.audio.done":

                print("Áudio concluído.")

            elif tipo == "response.done":

                print("Resposta concluída.")
                break

            elif tipo == "error":

                print()
                print("========================================")
                print("ERRO DA API")
                print("========================================")
                print(json.dumps(
                    evento,
                    indent=2,
                    ensure_ascii=False
                ))

                raise SystemExit(
                    "Teste interrompido."
                )

    audio = b"".join(audio_chunks)

    if not audio:
        raise SystemExit(
            "Nenhum áudio recebido."
        )

    # PCM 24 kHz / 16-bit / mono
    with wave.open(str(SAIDA_WAV), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(24000)
        f.writeframes(audio)

    print()
    print("========================================")
    print("ÁUDIO GERADO!")
    print("========================================")
    print("Arquivo:", SAIDA_WAV)
    print("Tamanho:", SAIDA_WAV.stat().st_size, "bytes")
    print("Áudio recebido:", len(audio), "bytes")


asyncio.run(main())
