import json
import re

from provedores.ollama import ProvedorOllama


class AnalisadorNexus:
    """
    Módulo responsável por analisar as fontes coletadas
    e extrair informações estruturadas para a NEXUS_AI.
    """

    def __init__(self):
        self.provedor = ProvedorOllama()

    def analisar(self, pergunta, fontes):

        if not fontes:
            return {
                "tipo": "analise",
                "resposta_extraida": None,
                "candidatos": [],
                "evidencias": [],
                "lacunas": [
                    "Nenhuma fonte válida encontrada."
                ],
                "ambiguidades": [],
                "fontes": [],
                "fontes_analisadas": 0
            }

        conteudo = "\n\n".join(fontes)

        print(
            f"Fontes recebidas: {len(fontes)}"
        )

        print(
            f"Caracteres enviados ao Ollama: "
            f"{len(conteudo)}"
        )

        print(
            f"Palavras enviadas ao Ollama: "
            f"{len(conteudo.split())}"
        )

        prompt = f"""
Você é o módulo de análise da NEXUS_AI.

Pergunta do usuário:
{pergunta}

Analise cuidadosamente as fontes fornecidas.

REGRAS:

1. Não invente informações.
2. Use somente informações presentes nas fontes.
3. Preserve números importantes.
4. Extraia diretamente a resposta para a pergunta.
5. Se não encontrar a resposta, use null.
6. Responda SOMENTE com JSON.
7. Não use Markdown.
8. Não escreva explicações fora do JSON.

FORMATO OBRIGATÓRIO:

{{
    "resposta_extraida": null,
    "candidatos": [],
    "evidencias": [],
    "lacunas": [],
    "ambiguidades": [],
    "fontes": []
}}

FONTES:

{conteudo}
"""

        resposta = self.provedor.gerar(
            prompt
        ).strip()

        resposta = self._limpar_resposta(
            resposta
        )

        dados = self._extrair_json(
            resposta
        )

        if dados is not None:

            dados.setdefault(
                "resposta_extraida",
                None
            )

            dados.setdefault(
                "candidatos",
                []
            )

            dados.setdefault(
                "evidencias",
                []
            )

            dados.setdefault(
                "lacunas",
                []
            )

            dados.setdefault(
                "ambiguidades",
                []
            )

            dados.setdefault(
                "fontes",
                []
            )

            dados["tipo"] = "analise"

            dados["fontes_analisadas"] = len(
                fontes
            )

            return dados

        print(
            "Aviso: Ollama não retornou JSON válido."
        )

        return {
            "tipo": "analise",
            "resposta_extraida": None,
            "candidatos": [],
            "evidencias": [
                resposta
            ],
            "lacunas": [
                "A resposta do modelo não pôde "
                "ser convertida para JSON."
            ],
            "ambiguidades": [],
            "fontes": [],
            "fontes_analisadas": len(fontes)
        }

    def _limpar_resposta(self, resposta):

        if not resposta:
            return ""

        # Remove códigos ANSI do terminal.
        resposta = re.sub(
            r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])",
            "",
            resposta
        )

        # Remove caracteres de controle.
        resposta = "".join(
            caractere
            for caractere in resposta
            if caractere in "\n\r\t"
            or ord(caractere) >= 32
        )

        resposta = resposta.strip()

        # Remove blocos Markdown.
        resposta = re.sub(
            r"^```(?:json)?\s*",
            "",
            resposta,
            flags=re.IGNORECASE
        )

        resposta = re.sub(
            r"\s*```$",
            "",
            resposta
        )

        return resposta.strip()

    def _extrair_json(self, resposta):

        if not resposta:
            return None

        # Primeira tentativa:
        # resposta inteira.
        try:

            dados = json.loads(
                resposta
            )

            if isinstance(dados, dict):
                return dados

        except json.JSONDecodeError:
            pass

        # Segunda tentativa:
        # localizar o primeiro objeto JSON.
        inicio = resposta.find("{")
        fim = resposta.rfind("}")

        if inicio == -1:
            return None

        if fim == -1:
            return None

        if fim <= inicio:
            return None

        trecho = resposta[
            inicio:fim + 1
        ]

        try:

            dados = json.loads(
                trecho
            )

            if isinstance(dados, dict):
                return dados

        except json.JSONDecodeError:
            pass

        # Terceira tentativa:
        # corrigir alguns caracteres
        # problemáticos produzidos pelo modelo.
        trecho = (
            trecho
            .replace("\x00", "")
            .replace("\r", "")
        )

        try:

            dados = json.loads(
                trecho
            )

            if isinstance(dados, dict):
                return dados

        except json.JSONDecodeError:
            return None

        return None
