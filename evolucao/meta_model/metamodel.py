"""
Meta-modelo simplificado para NEXUS.
Remove dependências de src.models
"""

class MetaModel:
    """Meta-modelo adaptado para NEXUS."""
    
    def __init__(self):
        self.experiencias = []
        self.melhor_score = 0.0
    
    def adicionar_experiencia(self, experiencia):
        """Adiciona uma experiência."""
        self.experiencias.append(experiencia)
        if experiencia.resultado_novo > self.melhor_score:
            self.melhor_score = experiencia.resultado_novo
        return len(self.experiencias)
    
    def get_melhores(self, quantidade=5):
        """Retorna as melhores experiências."""
        if not self.experiencias:
            return []
        ordenadas = sorted(
            self.experiencias,
            key=lambda x: x.resultado_novo,
            reverse=True
        )
        return ordenadas[:quantidade]
