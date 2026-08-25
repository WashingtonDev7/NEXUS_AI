import os
import sys
import torch

from provedores.base import ProvedorIA


class ProvedorNano(ProvedorIA):
    nome = "NEXUS_NANO"

    def __init__(
        self,
        projeto="/mnt/f/NEXUS/NEXUS_NANO/NEXUS_NANO",
        checkpoint="out-nexus/ckpt.pt",
        dataset="data/nexus_teste",
    ):
        self.projeto = projeto
        self.checkpoint = os.path.join(projeto, checkpoint)
        self.dataset = os.path.join(projeto, dataset)

        self.model = None
        self.encode = None
        self.decode = None

    def disponivel(self) -> bool:
        return (
            os.path.exists(self.projeto)
            and os.path.exists(self.checkpoint)
        )

    def _carregar(self):
        if self.model is not None:
            return

        if not self.disponivel():
            raise FileNotFoundError(
                f"NEXUS_NANO não encontrada em: {self.projeto}"
            )

        if self.projeto not in sys.path:
            sys.path.insert(0, self.projeto)

        from model import GPTConfig, GPT
        import tiktoken

        device = "cpu"

        checkpoint = torch.load(
            self.checkpoint,
            map_location=device
        )

        gptconf = GPTConfig(**checkpoint["model_args"])
        model = GPT(gptconf)

        state_dict = checkpoint["model"]

        unwanted_prefix = "_orig_mod."

        for k, v in list(state_dict.items()):
            if k.startswith(unwanted_prefix):
                state_dict[k[len(unwanted_prefix):]] = state_dict.pop(k)

        model.load_state_dict(state_dict)
        model.eval()
        model.to(device)

        meta_path = os.path.join(
            self.dataset,
            "meta.pkl"
        )

        if os.path.exists(meta_path):
            import pickle

            with open(meta_path, "rb") as f:
                meta = pickle.load(f)

            if meta.get("encoding") == "gpt2":
                enc = tiktoken.get_encoding("gpt2")

                self.encode = lambda texto: enc.encode(
                    texto,
                    allowed_special={"<|endoftext|>"}
                )

                self.decode = lambda tokens: enc.decode(tokens)

        if self.encode is None:
            enc = tiktoken.get_encoding("gpt2")

            self.encode = lambda texto: enc.encode(
                texto,
                allowed_special={"<|endoftext|>"}
            )

            self.decode = lambda tokens: enc.decode(tokens)

        self.model = model

    def gerar(
        self,
        prompt: str,
        max_new_tokens: int = 150,
        temperature: float = 0.7,
        top_k: int = 50,
    ) -> str:

        try:
            self._carregar()

            device = next(self.model.parameters()).device

            tokens = self.encode(prompt)

            x = torch.tensor(
                tokens,
                dtype=torch.long,
                device=device
            )[None, ...]

            with torch.no_grad():
                y = self.model.generate(
                    x,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    top_k=top_k
                )

            texto = self.decode(y[0].tolist())

            if texto.startswith(prompt):
                texto = texto[len(prompt):]

            return texto.strip()

        except Exception as e:
            return f"Erro na NEXUS_NANO: {e}"
