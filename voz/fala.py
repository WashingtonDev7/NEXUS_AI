import pyttsx3


class VozNexus:

    def __init__(self):
        self.engine = pyttsx3.init()

        # Velocidade da fala
        self.engine.setProperty("rate", 175)

        # Volume
        self.engine.setProperty("volume", 1.0)

        self._selecionar_voz()

    def _selecionar_voz(self):
        try:
            vozes = self.engine.getProperty("voices")

            # Procura primeiro uma voz portuguesa/brasileira
            for voz in vozes:
                texto = (
                    str(getattr(voz, "id", "")) + " " +
                    str(getattr(voz, "name", "")) + " " +
                    str(getattr(voz, "languages", ""))
                ).lower()

                if any(x in texto for x in [
                    "portuguese",
                    "português",
                    "brazil",
                    "brasil",
                    "pt-br",
                    "pt_br"
                ]):
                    self.engine.setProperty("voice", voz.id)
                    print(f"[NEXUS VOZ] Voz selecionada: {voz.name}")
                    return

            print("[NEXUS VOZ] Nenhuma voz PT-BR encontrada.")
            print("[NEXUS VOZ] Usando a voz padrão do Windows.")

        except Exception as e:
            print(f"[NEXUS VOZ] Erro ao selecionar voz: {e}")

    def falar(self, texto):
        if texto is None:
            return

        texto = str(texto).strip()

        if not texto:
            return

        print("[NEXUS VOZ] Falando...")

        try:
            self.engine.say(texto)
            self.engine.runAndWait()
        except Exception as e:
            print(f"[NEXUS VOZ] Erro ao falar: {e}")


voz_nexus = VozNexus()
