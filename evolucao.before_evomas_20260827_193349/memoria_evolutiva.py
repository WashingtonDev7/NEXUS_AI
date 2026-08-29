"""
Memória evolutiva da NEXUS_AI.

Armazena experiências produzidas durante o processo de evolução
e permite recuperá-las para orientar novas tentativas.
"""

import json
from pathlib import Path
from typing import List, Optional

from .experiencia import Experiencia


class MemoriaEvolutiva:
    """Gerencia as experiências evolutivas da NEXUS_AI."""

    def __init__(self, caminho: str = "evolucao/memoria.json"):
        self.caminho = Path(caminho)
        self.experiencias: List[Experiencia] = []

        self.carregar()

    def adicionar(self, experiencia: Experiencia):
        """Adiciona uma nova experiência à memória."""
        self.experiencias.append(experiencia)
        self.salvar()

    def salvar(self):
        """Salva todas as experiências em JSON."""
        self.caminho.parent.mkdir(parents=True, exist_ok=True)

        dados = [
            experiencia.para_dict()
            for experiencia in self.experiencias
        ]

        with open(self.caminho, "w", encoding="utf-8") as arquivo:
            json.dump(
                dados,
                arquivo,
                ensure_ascii=False,
                indent=2
            )

    def carregar(self):
        """Carrega experiências existentes."""
        if not self.caminho.exists():
            return

        try:
            with open(self.caminho, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)

            self.experiencias = [
                Experiencia.de_dict(item)
                for item in dados
            ]

        except (json.JSONDecodeError, TypeError, ValueError) as erro:
            print(f"NEXUS_AI: erro ao carregar memória evolutiva: {erro}")
            self.experiencias = []

    def todas(self) -> List[Experiencia]:
        """Retorna todas as experiências."""
        return self.experiencias

    def exitosas(self) -> List[Experiencia]:
        """Retorna somente experiências que melhoraram o resultado."""
        return [
            experiencia
            for experiencia in self.experiencias
            if experiencia.melhorou
        ]

    def recentes(self, quantidade: int = 5) -> List[Experiencia]:
        """Retorna as experiências mais recentes."""
        if quantidade <= 0:
            return []

        return self.experiencias[-quantidade:]

    def contexto(self, quantidade: int = 5) -> str:
        """
        Converte experiências recentes em contexto textual.

        Esse texto poderá futuramente ser enviado ao cérebro/meta-modelo
        para orientar novas decisões.
        """
        experiencias = self.recentes(quantidade)

        if not experiencias:
            return "Nenhuma experiência evolutiva registrada."

        linhas = ["Experiências anteriores da NEXUS_AI:", ""]

        for numero, experiencia in enumerate(experiencias, 1):
            resultado = "MELHOROU" if experiencia.melhorou else "NÃO MELHOROU"

            linhas.append(f"Experiência {numero}:")
            linhas.append(f"  Tarefa: {experiencia.tarefa}")
            linhas.append(f"  Ação: {experiencia.acao}")
            linhas.append(
                f"  Resultado: "
                f"{experiencia.resultado_anterior:.2%} → "
                f"{experiencia.resultado_novo:.2%}"
            )
            linhas.append(f"  Status: {resultado}")
            linhas.append(f"  Aprendizado: {experiencia.aprendizado}")
            linhas.append("")

        return "\n".join(linhas)

    def limpar(self):
        """Apaga todas as experiências da memória."""
        self.experiencias = []

        if self.caminho.exists():
            self.caminho.unlink()

    def __len__(self) -> int:
        """Quantidade de experiências armazenadas."""
        return len(self.experiencias)