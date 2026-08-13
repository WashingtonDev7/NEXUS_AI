class Percepcao:
    """
    Camada de percepção da NEXUS_AI.

    Responsável por receber a entrada bruta do usuário
    e preparar informações básicas para a compreensão.
    """

    def processar(self, entrada):
        if entrada is None:
            return ""

        texto = str(entrada).strip()

        return {
            "texto_original": texto,
            "texto_normalizado": texto.lower(),
            "tamanho": len(texto),
            "vazio": texto == ""
        }