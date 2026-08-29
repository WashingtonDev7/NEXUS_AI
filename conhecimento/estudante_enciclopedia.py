from pathlib import Path
import json
import re
from datetime import datetime

from provedores.deephat import ProvedorDeepHat


BASE = Path(r"F:\NEXUS\NEXUS_AI")

ENCICLOPEDIAS = BASE / "enciclopedia_ferramentas"

LEITURAS = (
    BASE
    / "conhecimento"
    / "aprendizado_enciclopedias"
)

ESTUDOS = (
    BASE
    / "conhecimento"
    / "estudos_enciclopedias"
)

ESTUDOS.mkdir(
    parents=True,
    exist_ok=True
)


class EstudanteEnciclopedia:

    def __init__(self):

        self.provedor = ProvedorDeepHat()

    # ==========================================================
    # LEITURA
    # ==========================================================

    def carregar_enciclopedia(self, nome):

        arquivo = LEITURAS / f"{nome}.json"

        if not arquivo.exists():
            raise FileNotFoundError(
                f"Leitura não encontrada: {arquivo}"
            )

        with arquivo.open(
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    # ==========================================================
    # LIMPEZA
    # ==========================================================

    def limpar_resposta(self, resposta):

        if not resposta:
            return ""

        resposta = resposta.strip()

        # Remove cercas de markdown caso o modelo use JSON.
        resposta = re.sub(
            r"^```(?:json)?",
            "",
            resposta,
            flags=re.IGNORECASE
        )

        resposta = re.sub(
            r"```$",
            "",
            resposta
        )

        return resposta.strip()

    # ==========================================================
    # ESTUDO
    # ==========================================================

    def estudar(self, nome):

        dados = self.carregar_enciclopedia(
            nome
        )

        blocos = dados.get(
            "blocos_conteudo",
            []
        )

        if not blocos:

            raise ValueError(
                f"A enciclopédia {nome} não possui conteúdo."
            )

        print()
        print("=" * 70)
        print(f"ESTUDANDO: {nome}")
        print("=" * 70)

        # ------------------------------------------------------
        # PRIMEIRA PASSAGEM
        # ------------------------------------------------------

        conhecimentos = []

        total = len(blocos)

        for indice, bloco in enumerate(
            blocos,
            1
        ):

            print(
                f"[{indice}/{total}] "
                f"Analisando conteúdo..."
            )

            prompt = f"""
Você é o estudante técnico da NEXUS_AI.

Você recebeu um trecho real da documentação
de uma enciclopédia de software/IA.

ENCICLOPÉDIA:
{nome}

TRECHO:
{bloco}

Sua tarefa NÃO é simplesmente resumir.

Você deve estudar o material e explicar o que
conseguiu compreender.

Analise:

1. O que é?
2. Para que serve?
3. Como funciona?
4. Quais são os principais componentes?
5. Como os componentes se relacionam?
6. Qual é o fluxo de funcionamento?
7. O que pode ser feito com isso?
8. Quais conceitos importantes aparecem?
9. O que está claramente explicado no trecho?
10. O que NÃO pode ser concluído apenas com este trecho?

IMPORTANTE:

- Use somente informações presentes no material.
- Não invente funcionalidades.
- Não transforme suposições em fatos.
- Diferencie claramente fato, inferência e dúvida.
- Explique tecnicamente com suas próprias palavras.
- Se o trecho não for suficiente, diga isso.

Responda exatamente neste formato:

O_QUE_E:
...

PARA_QUE_SERVE:
...

COMO_FUNCIONA:
...

COMPONENTES:
...

RELACAO_ENTRE_COMPONENTES:
...

FLUXO:
...

O_QUE_PODE_SER_FEITO:
...

CONCEITOS_IMPORTANTES:
...

O_QUE_REALMENTE_COMPREENDI:
...

O_QUE_AINDA_NAO_COMPREENDI:
...

EVIDENCIAS:
...
"""

            try:

                resposta = self.provedor.gerar_resposta(
                    prompt
                )

            except Exception as erro:

                print(
                    f"  ERRO: {erro}"
                )

                continue

            if not resposta:
                continue

            conhecimentos.append({
                "bloco": indice,
                "arquivo": self._extrair_arquivo(bloco),
                "analise": resposta.strip()
            })

        # ------------------------------------------------------
        # SÍNTESE
        # ------------------------------------------------------

        print()
        print("Construindo compreensão geral...")

        material = []

        for item in conhecimentos:

            material.append(
                f"""
=== BLOCO {item["bloco"]} ===

ARQUIVO:
{item["arquivo"]}

ANÁLISE:
{item["analise"]}
"""
            )

        material = "\n".join(material)

        # Evita mandar uma quantidade absurda de texto.
        # A análise já foi feita nos blocos.
        material = material[:60000]

        prompt_sintese = f"""
Você é o estudante principal da NEXUS_AI.

Você estudou partes da enciclopédia:

{nome}

Abaixo estão as análises produzidas durante o estudo.

{material}

Agora construa uma compreensão técnica geral.

NÃO diga simplesmente que leu.

Explique o que realmente foi compreendido.

Produza:

O_QUE_E:
explicação clara.

PARA_QUE_SERVE:
explicação clara.

COMO_FUNCIONA:
explique o funcionamento passo a passo.

COMPONENTES:
liste e explique os componentes importantes.

COMO_AS_PARTES_SE_RELACIONAM:
explique as relações.

FLUXO_COMPLETO:
descreva o caminho desde entrada até saída.

O_QUE_PODE_SER_FEITO:
aplicações identificadas na documentação.

CONCEITOS:
conceitos técnicos importantes.

O_QUE_FOI_COMPREENDIDO:
somente aquilo sustentado pelas análises.

O_QUE_NAO_FOI_COMPREENDIDO:
lacunas reais.

PONTOS_QUE_PRECISAM_DE_VERIFICACAO:
perguntas que deveriam ser respondidas para testar
se a compreensão está correta.

REGRA FUNDAMENTAL:

Não declare que algo foi aprendido somente porque apareceu
na documentação.

Se a informação não estiver suficientemente clara,
marque como "não compreendido" ou "compreensão parcial".
"""

        try:

            sintese = self.provedor.gerar_resposta(
                prompt_sintese
            )

        except Exception as erro:

            sintese = (
                f"Erro durante a síntese: {erro}"
            )

        # ------------------------------------------------------
        # VERIFICAÇÃO
        # ------------------------------------------------------

        print()
        print("Testando a compreensão...")

        prompt_verificacao = f"""
Você é o avaliador da NEXUS_AI.

A NEXUS estudou a enciclopédia:

{nome}

A compreensão produzida foi:

{sintese}

Avalie se essa compreensão realmente representa
o conteúdo estudado.

Crie perguntas técnicas de verificação.

Depois responda cada pergunta usando SOMENTE
a compreensão apresentada.

Para cada pergunta informe:

PERGUNTA:
...

RESPOSTA:
...

AVALIACAO:
CORRETA
PARCIAL
INCORRETA
NAO_SEI

Se a NEXUS não tiver informação suficiente,
use NAO_SEI.

No final escreva:

RESULTADO:
APROVADO

ou

RESULTADO:
PARCIAL

ou

RESULTADO:
REPROVADO

Não aprove uma compreensão apenas porque ela parece
bem escrita.
"""

        try:

            verificacao = self.provedor.gerar_resposta(
                prompt_verificacao
            )

        except Exception as erro:

            verificacao = (
                f"Erro durante verificação: {erro}"
            )

        # ------------------------------------------------------
        # CLASSIFICAÇÃO
        # ------------------------------------------------------

        verificacao_lower = verificacao.lower()

        if "resultado:\naprovado" in verificacao_lower:
            status = "compreendido"

        elif "resultado:\nparcial" in verificacao_lower:
            status = "compreensao_parcial"

        else:
            status = "nao_compreendido"

        # ------------------------------------------------------
        # REGISTRO
        # ------------------------------------------------------

        estudo = {

            "enciclopedia": nome,

            "data_estudo": datetime.now().isoformat(),

            "arquivos_lidos": dados.get(
                "arquivos_lidos",
                0
            ),

            "caracteres_lidos": dados.get(
                "caracteres_lidos",
                0
            ),

            "status": status,

            "sintese": sintese,

            "verificacao": verificacao,

            "analises": conhecimentos
        }

        destino = ESTUDOS / f"{nome}.json"

        with destino.open(
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                estudo,
                f,
                ensure_ascii=False,
                indent=2
            )

        print()
        print("=" * 70)
        print(f"ESTUDO FINALIZADO: {nome}")
        print(f"STATUS: {status}")
        print(f"SALVO EM: {destino}")
        print("=" * 70)

        return estudo

    # ==========================================================
    # ARQUIVO DE ORIGEM
    # ==========================================================

    def _extrair_arquivo(
        self,
        bloco
    ):

        primeira_linha = bloco.split(
            "\n",
            1
        )[0]

        if primeira_linha.startswith(
            "[ARQUIVO:"
        ):

            return (
                primeira_linha
                .replace(
                    "[ARQUIVO:",
                    ""
                )
                .replace(
                    "]",
                    ""
                )
                .strip()
            )

        return "origem não identificada"


if __name__ == "__main__":

    import sys

    if len(sys.argv) < 2:

        print(
            "Uso:"
        )

        print(
            "python estudante_enciclopedia.py NOME"
        )

        print()
        print(
            "Exemplo:"
        )

        print(
            "python estudante_enciclopedia.py nasa-prithvi"
        )

        raise SystemExit(1)

    nome = sys.argv[1]

    estudante = EstudanteEnciclopedia()

    estudante.estudar(nome)
