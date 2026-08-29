from pathlib import Path
import re

arquivo = Path("cerebro/ciclo.py")
texto = arquivo.read_text(encoding="utf-8")

# Importa EvoMAS
import_anchor = "from memoria.memoria import buscar_aproximado"

if "from evolucao.evo_mas import EvoMAS" not in texto:
    texto = texto.replace(
        import_anchor,
        import_anchor + "\nfrom evolucao.evo_mas import EvoMAS",
        1,
    )

# Inicializa EvoMAS
init_anchor = "        self.decisor = DecisorNexus()"

if "self.evomas = EvoMAS()" not in texto:
    texto = texto.replace(
        init_anchor,
        init_anchor + "\n        self.evomas = EvoMAS()",
        1,
    )

# Orientação evolutiva antes da execução
plan_anchor = "        print(f\"Plano    : {estado.plano}\")"

if "estado = self.evomas.orientar(estado)" not in texto:
    texto = texto.replace(
        plan_anchor,
        plan_anchor
        + "\n\n"
        + "        # 4.5. Orientação pelo histórico evolutivo\n"
        + "        estado = self.evomas.orientar(estado)\n",
        1,
    )

# Registro evolutivo depois da avaliação
eval_anchor = "        estado = self.avaliador.avaliar(estado)"

if "self.evomas.registrar(estado)" not in texto:
    texto = texto.replace(
        eval_anchor,
        eval_anchor
        + "\n\n"
        + "        # 6.5. Registro da experiência evolutiva\n"
        + "        experiencia = self.evomas.registrar(estado)\n"
        + "        print(\n"
        + '            f"   EvoMAS: experiência registrada | "\n'
        + '            f"score={experiencia.resultado_novo:.2%} | "\n'
        + '            f"melhorou={experiencia.melhorou}"\n'
        + "        )",
        1,
    )

arquivo.write_text(texto, encoding="utf-8")

print("OK: EvoMAS integrado ao ciclo.py")
