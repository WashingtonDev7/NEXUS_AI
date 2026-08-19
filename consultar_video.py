import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("DASHSCOPE_API_KEY")
task = "d24ba384-95ab-4cf1-ba73-0afa5e72698f"

url = f"https://dashscope-intl.aliyuncs.com/api/v1/tasks/{task}"

headers = {
    "Authorization": f"Bearer {key}"
}

print("🎬 Aguardando o Alibaba terminar o vídeo...")

while True:
    response = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    data = response.json()
    output = data.get("output", {})
    status = output.get("task_status")

    print(f"⏳ Status: {status}")

    if status == "SUCCEEDED":
        print("\n✅ VÍDEO PRONTO!")
        print(output)
        break

    if status in ("FAILED", "CANCELED", "UNKNOWN"):
        print("\n❌ Geração terminou com erro:")
        print(output)
        break

    time.sleep(15)
