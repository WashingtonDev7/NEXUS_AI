import os
import requests

key = os.getenv("TAVILY_API_KEY")

if not key:
    raise SystemExit("ERRO: TAVILY_API_KEY não est configurada.")

url = "https://api.tavily.com/search"

headers = {
    "Authorization": f"Bearer {key}",
    "Content-Type": "application/json",
}

payload = {
    "query": "o que  memria",
    "search_depth": "basic",
    "topic": "general",
    "max_results": 3,
}

response = requests.post(
    url,
    headers=headers,
    json=payload,
    timeout=20,
)

print("HTTP:", response.status_code)

if response.status_code == 200:
    data = response.json()
    print("TAVILY OK")
    print("Resultados:", len(data.get("results", [])))

    for i, item in enumerate(data.get("results", []), 1):
        print(f"\n{i}. {item.get('title')}")
        print(item.get("url"))
        print(item.get("content", "")[:200])
else:
    print("Resposta:", response.text[:1000])
