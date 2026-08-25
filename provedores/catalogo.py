from provedores.base import ProvedorIA


class CatalogoProvedores:

    def __init__(self):

        self.provedores = {}

        # DeepHat — modelo local via llama.cpp/Vulkan
        try:
            from provedores.deephat import ProvedorDeepHat

            deephat = ProvedorDeepHat()

            if deephat.disponivel():
                self.provedores["deephat"] = deephat
                print("NEXUS_AI: DeepHat disponível.")
            else:
                print("NEXUS_AI: DeepHat indisponível.")

        except Exception as erro:
            print(
                "NEXUS_AI: DeepHat não carregado "
                f"(opcional): {erro}"
            )

        # NEXUS_NANO local
        try:
            from provedores.nano import ProvedorNano

            nano = ProvedorNano()

            if nano.disponivel():
                self.provedores["nano"] = nano
                print("NEXUS_AI: NEXUS_NANO disponível.")
            else:
                print("NEXUS_AI: NEXUS_NANO indisponível.")

        except Exception as erro:
            print(
                "NEXUS_AI: NEXUS_NANO não carregada "
                f"(opcional): {erro}"
            )

        # Gemini opcional
        try:
            from provedores.gemini import ProvedorGemini

            gemini = ProvedorGemini()

            if gemini.disponivel():
                self.provedores["gemini"] = gemini
                print("NEXUS_AI: Gemini disponível.")
            else:
                print("NEXUS_AI: Gemini indisponível.")

        except Exception as erro:
            print(
                "NEXUS_AI: Gemini não carregado "
                f"(opcional): {erro}"
            )

        self.capacidades = {

            "deephat": {
                "local": True,
                "gratuito": True,
                "pesquisa": False,
                "programacao": True,
                "resumo": True,
                "analise": True,
                "geral": True
            },

            "nano": {
                "local": True,
                "gratuito": True,
                "pesquisa": False,
                "programacao": False,
                "resumo": True,
                "analise": False,
                "geral": True
            },

            "gemini": {
                "local": False,
                "gratuito": True,
                "pesquisa": False,
                "programacao": True,
                "resumo": True,
                "analise": True,
                "geral": True
            }
        }

    def listar(self):
        return list(self.provedores.keys())

    def obter(self, nome: str):
        return self.provedores.get(nome)

    def disponiveis(self):
        return [
            nome
            for nome, p in self.provedores.items()
            if p.disponivel()
        ]

    def capacidade(self, nome: str, tarefa: str) -> bool:
        return self.capacidades.get(
            nome,
            {}
        ).get(tarefa, False)
