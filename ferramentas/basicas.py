"""
Ferramentas básicas da NEXUS.
"""

from datetime import datetime
import platform
import os


def data_hora_atual() -> str:
    agora = datetime.now()
    return agora.strftime("%d/%m/%Y %H:%M:%S")


def info_sistema() -> str:
    return (
        f"Sistema: {platform.system()} {platform.release()}\n"
        f"Python : {platform.python_version()}\n"
        f"Máquina: {platform.machine()}"
    )


def listar_arquivos(pasta: str = ".") -> list:
    try:
        return sorted(os.listdir(pasta))
    except Exception as e:
        return [f"Erro: {e}"]
