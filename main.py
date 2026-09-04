#!/usr/bin/env python3
"""
NEXUS_AI v3.0 com NexusAgent (auto-evolutivo)
Integração do motor de IA local mais avançado.
"""

import sys
import json
import subprocess
from pathlib import Path

from cerebro.ciclo import CicloNexus
from cerebro.identidade import NOME, VERSAO, CRIADOR
from provedores.gerenciador_deephat import parar_deephat

# ============================================================
# CONFIGURAÇÃO DOS CAMINHOS
# ============================================================
BASE_DIR = Path(__file__).parent
NEXUS_AGENT_DIR = Path("F:/NEXUS/nexus-agent")
NEXUS_VENV_PYTHON = NEXUS_AGENT_DIR / "venv" / "Scripts" / "python.exe"
NEXUS_CMD = None
NEXUS_DISPONIVEL = False

# ============================================================
# DETECÇÃO DO NEXUSAGENT
# ============================================================
if NEXUS_VENV_PYTHON.exists():
    test_cmd = [str(NEXUS_VENV_PYTHON), "-m", "nexus", "status"]
    try:
        result = subprocess.run(test_cmd, capture_output=True, timeout=10)
        if result.returncode == 0:
            NEXUS_CMD = [str(NEXUS_VENV_PYTHON), "-m", "nexus"]
            NEXUS_DISPONIVEL = True
            print("🧠 NexusAgent detectado (via python -m nexus).")
        else:
            print("⚠️ NexusAgent não respondeu (código de saída != 0).")
    except subprocess.TimeoutExpired:
        print("⚠️ NexusAgent não respondeu dentro do tempo limite (10s).")
    except Exception as e:
        print(f"⚠️ Erro ao testar NexusAgent: {e}")

if not NEXUS_DISPONIVEL:
    nexus_exe = NEXUS_AGENT_DIR / "venv" / "Scripts" / "nexus.exe"
    if nexus_exe.exists():
        try:
            result2 = subprocess.run([str(nexus_exe), "status"], capture_output=True, timeout=10)
            if result2.returncode == 0:
                NEXUS_CMD = [str(nexus_exe)]
                NEXUS_DISPONIVEL = True
                print("🧠 NexusAgent detectado (via nexus.exe).")
        except subprocess.TimeoutExpired:
            print("⚠️ NexusAgent (exe) não respondeu dentro do tempo limite.")
        except Exception as e:
            print(f"⚠️ Erro ao testar nexus.exe: {e}")

if not NEXUS_DISPONIVEL:
    try:
        result3 = subprocess.run(["nexus", "status"], capture_output=True, timeout=10)
        if result3.returncode == 0:
            NEXUS_CMD = ["nexus"]
            NEXUS_DISPONIVEL = True
            print("🧠 NexusAgent detectado (comando global).")
    except:
        pass

if not NEXUS_DISPONIVEL:
    print("⚠️ NexusAgent não encontrado. Usando fallback.")

# ============================================================
# FUNÇÃO PARA CHAMAR O NEXUSAGENT (COM DETECÇÃO DE SKILLS)
# ============================================================
def chamar_nexus(pergunta: str) -> str:
    """Chama o NexusAgent e retorna a resposta.
       Se a resposta for uma skill (código Python), retorna None para acionar fallback.
    """
    if not NEXUS_DISPONIVEL or not NEXUS_CMD:
        return None
    try:
        resultado = subprocess.run(
            NEXUS_CMD + ["run", pergunta],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=90
        )
        if resultado.returncode == 0:
            saida = resultado.stdout
            if "Agent Response:" in saida:
                partes = saida.split("Agent Response:", 1)
                resposta = partes[1].strip()
                linhas = resposta.split("\n")
                linhas_filtradas = [l for l in linhas if not l.startswith("┌") and not l.startswith("└")]
                resposta_limpa = "\n".join(linhas_filtradas).strip()

                # --- DETECTA SE É UMA SKILL (código Python) ---
                if ("[NEW SKILL]" in resposta_limpa or
                    "```python" in resposta_limpa or
                    "def " in resposta_limpa and "return" in resposta_limpa):
                    print("🔧 NexusAgent gerou uma skill em vez de resposta direta. Usando fallback...")
                    return None  # aciona fallback
                return resposta_limpa
            return saida.strip()
        else:
            return f"Erro no NexusAgent: {resultado.stderr}"
    except subprocess.TimeoutExpired:
        return "Erro: tempo limite excedido (90s)."
    except Exception as e:
        return f"Erro ao chamar NexusAgent: {e}"

# ============================================================
# FALLBACK: AGENT-KB (COM BASE DE CONHECIMENTO LOCAL)
# ============================================================
AGENT_KB_PATH = BASE_DIR / "laboratorio_evolucao" / "Agent-KB" / "Agent-KB-GAIA" / "experimento_nexus"
sys.path.insert(0, str(AGENT_KB_PATH))
AGENT_KB_DISPONIVEL = False
try:
    from orchestrator_nexus import agent_kb_solve
    AGENT_KB_DISPONIVEL = True
    print("🧠 Agent-KB disponível como fallback.")
except ImportError as e:
    print(f"⚠️ Agent-KB não disponível: {e}")

CONHECIMENTO_PATH = AGENT_KB_PATH / "conhecimento.json" if AGENT_KB_PATH.exists() else None

# ============================================================
# MAIN
# ============================================================
def main():
    nexus = CicloNexus()
    print("=" * 50)
    print(f"  {NOME} v{VERSAO}")
    print(f"  Criado por {CRIADOR}")
    if NEXUS_DISPONIVEL:
        print("  🧠 Motor: NexusAgent (auto-evolutivo)")
    elif AGENT_KB_DISPONIVEL:
        print("  🧠 Motor: Agent-KB (fallback)")
    else:
        print("  🧠 Motor: CicloNexus (básico)")
    print("=" * 50)
    print("\nComandos:")
    print("  sair       → encerra")
    print("  status     → mostra status")
    if NEXUS_DISPONIVEL:
        print("  🤖 NexusAgent: memória persistente e auto-evolução")
    print()

    while True:
        try:
            mensagem = input("Você: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nNEXUS_AI: Até logo!")
            break

        if not mensagem:
            continue

        if mensagem.lower() in ("sair", "exit", "quit"):
            print("NEXUS_AI: Até logo, Washington!")
            break

        if mensagem.lower() == "status":
            print("\n" + "=" * 50)
            print("  STATUS DA NEXUS_AI")
            print("=" * 50)
            print(f"  NexusAgent disponível: {NEXUS_DISPONIVEL}")
            if CONHECIMENTO_PATH and CONHECIMENTO_PATH.exists():
                try:
                    with open(CONHECIMENTO_PATH, 'r', encoding='utf-8') as f:
                        dados = json.load(f)
                        print(f"  Fatos aprendidos (fallback): {len(dados)}")
                except:
                    pass
            if NEXUS_DISPONIVEL and NEXUS_CMD:
                try:
                    result = subprocess.run(NEXUS_CMD + ["status"], capture_output=True, text=True, timeout=5)
                    print(result.stdout.strip())
                except:
                    print("  Não foi possível obter status detalhado do NexusAgent.")
            print("=" * 50 + "\n")
            continue

        # --- PROCESSAMENTO NORMAL ---
        print("\n" + "=" * 50)
        print(f"  Processando: {mensagem[:60]}..." if len(mensagem) > 60 else f"  Processando: {mensagem}")
        print("=" * 50 + "\n")

        try:
            if NEXUS_DISPONIVEL:
                resposta = chamar_nexus(mensagem)
                # Se a resposta for None ou contiver erro, usa fallback
                if resposta is None or (isinstance(resposta, str) and "Erro" in resposta):
                    print("⚠️ NexusAgent não forneceu resposta direta. Usando fallback...")
                    if AGENT_KB_DISPONIVEL:
                        resposta = agent_kb_solve(mensagem)
                    else:
                        resposta = nexus.processar(mensagem)
            elif AGENT_KB_DISPONIVEL:
                resposta = agent_kb_solve(mensagem)
            else:
                resposta = nexus.processar(mensagem)

            print(f"\nNEXUS_AI: {resposta}\n")

        except Exception as erro:
            print(f"\n❌ Erro: {erro}\n")

    parar_deephat()

if __name__ == "__main__":
    main()