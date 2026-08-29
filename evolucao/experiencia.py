"""
Sistema de experiências evolutivas da NEXUS_AI.

Registra tentativas, resultados e aprendizados para que
o ciclo evolutivo possa usar experiências anteriores.
"""

from dataclasses import dataclass, asdict
from typing import Dict, Any
import json


@dataclass
class Experiencia:
    """
    Representa uma experiência da NEXUS_AI.

    Uma experiência registra:
    - o problema/tarefa;
    - o que a NEXUS tentou;
    - o resultado anterior;
    - o resultado obtido;
    - se houve melhoria;
    - o aprendizado produzido.
    """

    tarefa: str
    acao: str
    estado_anterior: str
    estado_novo: str
    resultado_anterior: float
    resultado_novo: float
    melhorou: bool
    aprendizado: str

    def para_dict(self) -> Dict[str, Any]:
        """Converte a experiência para dicionário."""
        return asdict(self)

    def para_json(self) -> str:
        """Converte a experiência para JSON."""
        return json.dumps(
            self.para_dict(),
            ensure_ascii=False,
            indent=2
        )

    @classmethod
    def de_dict(cls, dados: Dict[str, Any]) -> "Experiencia":
        """Cria uma experiência a partir de um dicionário."""
        return cls(**dados)

    @classmethod
    def de_json(cls, texto: str) -> "Experiencia":
        """Cria uma experiência a partir de JSON."""
        return cls.de_dict(json.loads(texto))