
"""
Gerenciador automÃ¡tico do servidor DeepHat.

A NEXUS inicia o llama-server quando necessÃ¡rio e
espera o servidor realmente ficar saudÃ¡vel antes
de continuar.
"""

import os
import subprocess
import time
import urllib.request
import urllib.error


HOST = "127.0.0.1"
PORTA = 8080

LLAMA_SERVER = r"C:\Users\washi\llama.cpp\build\bin\Release\llama-server.exe"
MODELO = r"F:\NEXUS\models\DeepHat\DeepHat-V1-7B.Q4_K_M.gguf"

HEALTH_URL = f"http://{HOST}:{PORTA}/health"

_processo_deephat = None


def servidor_disponivel() -> bool:
    """
    Verifica se o DeepHat estÃ¡ realmente saudÃ¡vel.

    NÃ£o basta a porta 8080 estar aberta.
    O endpoint /health precisa responder HTTP 200
    com status OK.
    """
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=2) as resposta:
            if resposta.status != 200:
                return False

            conteudo = resposta.read().decode("utf-8").strip()

            return '"status":"ok"' in conteudo

    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def iniciar_deephat(timeout=180) -> bool:
    """
    Garante que o DeepHat esteja rodando e saudÃ¡vel.

    Se jÃ¡ estiver saudÃ¡vel, retorna True.

    Caso contrÃ¡rio, inicia o llama-server e espera
    atÃ© que o endpoint /health responda corretamente.
    """

    global _processo_deephat

    # --------------------------------------------------
    # 1. Verificar se jÃ¡ estÃ¡ saudÃ¡vel
    # --------------------------------------------------

    if servidor_disponivel():
        print("NEXUS: DeepHat jÃ¡ estÃ¡ rodando.")
        return True

    print("NEXUS: DeepHat nÃ£o estÃ¡ rodando.")
    print("NEXUS: iniciando llama-server...")

    # --------------------------------------------------
    # 2. Verificar arquivos necessÃ¡rios
    # --------------------------------------------------

    if not os.path.exists(LLAMA_SERVER):
        print("NEXUS: ERRO â€” llama-server nÃ£o encontrado:")
        print(LLAMA_SERVER)
        return False

    if not os.path.exists(MODELO):
        print("NEXUS: ERRO â€” modelo DeepHat nÃ£o encontrado:")
        print(MODELO)
        return False

    # --------------------------------------------------
    # 3. Iniciar llama-server
    # --------------------------------------------------

    try:
        _processo_deephat = subprocess.Popen(
            [
                LLAMA_SERVER,
                "-m",
                MODELO,
                "-ngl",
                "99",
                "--host",
                HOST,
                "--port",
                str(PORTA),
            ],
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
        )

    except Exception as erro:
        print(f"NEXUS: erro ao iniciar DeepHat: {erro}")
        return False

    # --------------------------------------------------
    # 4. Esperar o servidor ficar realmente saudÃ¡vel
    # --------------------------------------------------

    print("NEXUS: aguardando DeepHat carregar...")

    inicio = time.time()

    while time.time() - inicio < timeout:

        # Primeiro verifica o processo
        if _processo_deephat.poll() is not None:
            print(
                "NEXUS: ERRO â€” llama-server encerrou "
                "antes de ficar disponÃ­vel."
            )
            return False

        # Depois verifica a API
        if servidor_disponivel():
            print("NEXUS: DeepHat iniciado com sucesso!")
            print(
                f"NEXUS: servidor disponÃ­vel em "
                f"http://{HOST}:{PORTA}"
            )
            print("NEXUS: health check â†’ OK")
            return True

        time.sleep(0.5)

    # --------------------------------------------------
    # 5. Timeout
    # --------------------------------------------------

    print(f"NEXUS: tempo limite de {timeout}s atingido.")
    print("NEXUS: DeepHat nÃ£o ficou saudÃ¡vel.")

    return False


def parar_deephat():
    """
    Encerra o DeepHat iniciado pela NEXUS.
    """

    global _processo_deephat

    if _processo_deephat is None:
        print("NEXUS: nenhum DeepHat iniciado por este processo.")
        return

    if _processo_deephat.poll() is None:

        print("NEXUS: encerrando DeepHat...")

        _processo_deephat.terminate()

        try:
            _processo_deephat.wait(timeout=5)
            print("NEXUS: DeepHat encerrado.")

        except subprocess.TimeoutExpired:

            print(
                "NEXUS: DeepHat nÃ£o encerrou normalmente. "
                "ForÃ§ando encerramento..."
            )

            _processo_deephat.kill()

    _processo_deephat = None


if __name__ == "__main__":

    print("Verificando DeepHat...")

    if iniciar_deephat():
        print("DisponÃ­vel: True")
    else:
        print("DisponÃ­vel: False")

