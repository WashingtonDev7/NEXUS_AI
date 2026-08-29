from pathlib import Path
import re

path = Path("cerebro/executor.py")
texto = path.read_text(encoding="utf-8")

marcador = "# EVO MAS CONTEXTO"
if marcador in texto:
    print("O contexto EvoMAS já foi inserido no executor.")
    raise SystemExit(0)

# Procuramos chamadas onde o prompt já está pronto.
padroes = [
    r'(?m)^(?P<indent>\s*)(?P<chamada>.*(?:gerar_resposta|consultar|chat|completion).*)$',
]

# A estratégia mais segura nesta versão é inserir uma função auxiliar
# no próprio ExecutorNexus e usá-la imediatamente antes das chamadas
# que recebem "prompt".

funcao_auxiliar = r'''
    def _aplicar_contexto_evomas(self, estado, prompt: str) -> str:
        """Adiciona experiências evolutivas ao prompt quando existirem."""
        contexto = ""

        try:
            contexto = (
                getattr(estado, "metadados", {}) or {}
            ).get("experiencia_evolutiva", "")
        except Exception:
            contexto = ""

        if not contexto:
            return prompt

        return (
            prompt
            + "\n\n"
            + "=== EXPERIÊNCIA EVOLUTIVA DA NEXUS ===\n"
            + "Use esta experiência anterior como referência.\n"
            + "Não trate a experiência como verdade factual.\n"
            + "Aplique somente a estratégia que puder melhorar a execução.\n"
            + contexto
            + "\n=== FIM DA EXPERIÊNCIA EVOLUTIVA ===\n"
        )
'''

# Inserir auxiliar antes do primeiro método da classe, se possível.
classe = re.search(
    r'(?m)^class ExecutorNexus.*?:\s*$',
    texto
)

if not classe:
    raise SystemExit("ERRO: class ExecutorNexus não encontrada.")

pos = classe.end()
texto = texto[:pos] + "\n" + funcao_auxiliar + texto[pos:]


# ============================================================
# Localizar todo "prompt = ..." e aplicar contexto depois.
# Trabalhamos sobre atribuições simples de prompt.
# ============================================================

padrao_prompt = re.compile(
    r'(?m)^(?P<indent>\s*)prompt\s*=\s*([^\n]+)$'
)

matches = list(padrao_prompt.finditer(texto))

if not matches:
    raise SystemExit(
        "ERRO: nenhuma atribuição simples de 'prompt =' encontrada."
    )

offset = 0
alterados = 0

for match in matches:
    inicio = match.end() + offset

    linha = match.group("indent")

    injecao = (
        f"\n{linha}{marcador} aplicado"
        f"\n{linha}prompt = self._aplicar_contexto_evomas(estado, prompt)"
    )

    texto = texto[:inicio] + injecao + texto[inicio:]

    offset += len(injecao)
    alterados += 1


path.write_text(texto, encoding="utf-8")

print(f"OK: contexto EvoMAS aplicado em {alterados} ponto(s) de prompt.")
