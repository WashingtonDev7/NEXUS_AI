from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class EstadoPensamento:
    pergunta: str
    objetivo: Optional[str] = None
    intencao: Optional[str] = None          # conversa | pesquisa | memoria | ferramenta | codigo
    plano: List[str] = field(default_factory=list)
    informacoes: List[str] = field(default_factory=list)
    fontes: List[str] = field(default_factory=list)
    resposta: Optional[str] = None
    confianca: float = 0.0
    metadados: Dict[str, Any] = field(default_factory=dict)
    criado_em: str = field(default_factory=lambda: datetime.now().isoformat())

    def adicionar_info(self, texto: str, origem: str = "sistema"):
        if texto and texto.strip():
            self.informacoes.append(f"[{origem}] {texto.strip()}")

    def adicionar_fonte(self, url: str):
        if url and url not in self.fontes:
            self.fontes.append(url)

    def mostrar(self):
        print("\n=== ESTADO DO NEXUS ===")
        print(f"Pergunta : {self.pergunta}")
        print(f"Objetivo : {self.objetivo}")
        print(f"Intenção : {self.intencao}")
        print(f"Plano    : {self.plano}")
        print(f"Confiança: {self.confianca:.1f}%")
        print(f"Fontes   : {len(self.fontes)}")
        print(f"Infos    : {len(self.informacoes)}")
        if self.resposta:
            print(f"Resposta : {self.resposta[:200]}{'...' if len(self.resposta or '') > 200 else ''}")
        print("=======================\n")
