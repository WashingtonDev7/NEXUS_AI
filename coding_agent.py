
"""
coding_agent.py
Motor de evoluÃ§Ã£o da NEXUS_AI.

O HGM:

1. lÃª as regras de evoluÃ§Ã£o da NEXUS_AI;
2. observa o estado atual do projeto;
3. consulta a memÃ³ria evolutiva;
4. identifica conhecimentos relevantes para o objetivo atual;
5. cria uma proposta de evoluÃ§Ã£o;
6. modifica somente o que for necessÃ¡rio;
7. testa a alteraÃ§Ã£o;
8. aprende com sucesso ou erro;
9. registra a experiÃªncia para os prÃ³ximos ciclos;
10. reutiliza esse aprendizado em futuras evoluÃ§Ãµes.

O objetivo NÃƒO Ã© produzir mÃ©tricas.

O objetivo Ã© transformar experiÃªncia em memÃ³ria reutilizÃ¡vel
e memÃ³ria reutilizÃ¡vel em evoluÃ§Ã£o real da NEXUS_AI.
"""

from __future__ import annotations

import json
import logging
import re
import shutil
import subprocess
import sys
import time

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


# ============================================================
# CONFIGURAÃ‡ÃƒO
# ============================================================

@dataclass
class ConfiguracaoHGM:
    """ConfiguraÃ§Ã£o central do motor HGM."""

    raiz_projeto: Path = Path(__file__).resolve().parent

    documento_evolucao: Path = Path(
        "nexus_evolution.md"
    )

    memoria_arquivo: Path = Path(
        "laboratorio_evolucao/memoria_evolutiva.jsonl"
    )

    log_arquivo: Path = Path(
        "logs/hgm.log"
    )

    timeout_execucao: int = 120

    max_experiencias_memoria: int = 20

    max_arquivos_contexto: int = 80

    max_contexto_arquivo: int = 30000

    ignorar_diretorios: tuple = (
        ".git",
    ".venv",
    "venv",
    ".venv_tts",
    "f5venv",
    "venv_backup",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    "logs",
    ".nexus_hgm_snapshots",
)

    extensoes_codigo: tuple = (
        ".py",
        ".json",
        ".md",
        ".txt",
        ".yaml",
        ".yml",
        ".toml",
    )


# ============================================================
# EXPERIÃŠNCIA EVOLUTIVA
# ============================================================

@dataclass
class ExperienciaHGM:
    objetivo: str
    alteracoes: List[str]
    sucesso: bool
    resultado: str
    erro: str
    aprendizado: str
    duracao: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "data": time.strftime(
                "%Y-%m-%dT%H:%M:%S"
            ),
            "objetivo": self.objetivo,
            "alteracoes": self.alteracoes,
            "sucesso": self.sucesso,
            "resultado": self.resultado,
            "erro": self.erro,
            "aprendizado": self.aprendizado,
            "duracao": self.duracao,
        }


# ============================================================
# MEMÃ“RIA EVOLUTIVA
# ============================================================

class MemoriaHGM:
    """
    MemÃ³ria persistente do HGM.

    A memÃ³ria nÃ£o Ã© apenas um histÃ³rico.

    O HGM tenta identificar experiÃªncias relacionadas ao
    objetivo atual para reutilizar conhecimentos anteriores.
    """

    def __init__(
        self,
        arquivo: Path,
    ):
        self.arquivo = arquivo

        self.arquivo.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def salvar_experiencia(
        self,
        experiencia: ExperienciaHGM,
    ):
        with self.arquivo.open(
            "a",
            encoding="utf-8",
        ) as arquivo:

            arquivo.write(
                json.dumps(
                    experiencia.to_dict(),
                    ensure_ascii=False,
                )
                + "\n"
            )

    def carregar(
        self,
        limite: int = 20,
    ) -> List[Dict[str, Any]]:

        if not self.arquivo.exists():
            return []

        linhas = self.arquivo.read_text(
            encoding="utf-8",
            errors="replace",
        ).splitlines()

        experiencias = []

        for linha in linhas[-limite:]:
            try:
                experiencias.append(
                    json.loads(linha)
                )

            except json.JSONDecodeError:
                continue

        return experiencias

    @staticmethod
    def _palavras(
        texto: str,
    ) -> set[str]:

        texto = texto.lower()

        return set(
            re.findall(
                r"[a-zÃ¡Ã Ã¢Ã£Ã©ÃªÃ­Ã³Ã´ÃµÃºÃ§0-9_]+",
                texto,
            )
        )

    def _relevancia(
        self,
        objetivo: str,
        experiencia: Dict[str, Any],
    ) -> int:

        objetivo_palavras = self._palavras(
            objetivo
        )

        texto_experiencia = " ".join(
            [
                str(
                    experiencia.get(
                        "objetivo",
                        "",
                    )
                ),
                str(
                    experiencia.get(
                        "resultado",
                        "",
                    )
                ),
                str(
                    experiencia.get(
                        "erro",
                        "",
                    )
                ),
                str(
                    experiencia.get(
                        "aprendizado",
                        "",
                    )
                ),
                " ".join(
                    str(item)
                    for item in experiencia.get(
                        "alteracoes",
                        [],
                    )
                ),
            ]
        )

        experiencia_palavras = self._palavras(
            texto_experiencia
        )

        return len(
            objetivo_palavras
            & experiencia_palavras
        )

    def contexto_aprendizado(
        self,
        objetivo: str = "",
        limite: int = 20,
    ) -> str:

        experiencias = self.carregar(
            limite
        )

        if not experiencias:
            return (
                "Nenhuma experiÃªncia evolutiva "
                "foi registrada ainda."
            )

        experiencias_com_relevancia = []

        for experiencia in experiencias:

            relevancia = self._relevancia(
                objetivo,
                experiencia,
            )

            experiencia_com_relevancia = dict(
                experiencia
            )

            experiencia_com_relevancia[
                "_relevancia"
            ] = relevancia

            experiencias_com_relevancia.append(
                experiencia_com_relevancia
            )

        experiencias_com_relevancia.sort(
            key=lambda item: (
                item.get(
                    "_relevancia",
                    0,
                ),
                item.get(
                    "data",
                    "",
                ),
            ),
            reverse=True,
        )

        partes = []

        for numero, experiencia in enumerate(
            experiencias_com_relevancia,
            start=1,
        ):

            partes.append(
                f"""
EXPERIÃŠNCIA RELEVANTE {numero}

RELEVÃ‚NCIA:
{experiencia.get("_relevancia", 0)}

DATA:
{experiencia.get("data", "")}

OBJETIVO:
{experiencia.get("objetivo", "")}

SUCESSO:
{experiencia.get("sucesso", False)}

ALTERAÃ‡Ã•ES:
{experiencia.get("alteracoes", [])}

RESULTADO:
{experiencia.get("resultado", "")}

ERRO:
{experiencia.get("erro", "")}

APRENDIZADO:
{experiencia.get("aprendizado", "")}
""".strip()
            )

        return "\n\n".join(
            partes
        )


# ============================================================
# DOCUMENTO DE EVOLUÃ‡ÃƒO
# ============================================================

class DocumentoEvolucao:
    """
    Carrega nexus_evolution.md.

    Esse documento representa a direÃ§Ã£o conceitual da
    evoluÃ§Ã£o da NEXUS_AI.
    """

    def __init__(
        self,
        caminho: Path,
    ):
        self.caminho = caminho

    def carregar(self) -> str:

        if not self.caminho.exists():

            return (
                "O arquivo nexus_evolution.md "
                "ainda nÃ£o foi encontrado."
            )

        return self.caminho.read_text(
            encoding="utf-8",
            errors="replace",
        )


# ============================================================
# LEITOR DO PROJETO
# ============================================================

class LeitorProjeto:
    """Permite ao HGM observar a NEXUS_AI."""

    def __init__(
        self,
        config: ConfiguracaoHGM,
    ):
        self.config = config

    def listar_arquivos(self) -> List[Path]:

        arquivos = []

        for caminho in self.config.raiz_projeto.rglob("*"):

            if not caminho.is_file():
                continue

            if any(
                parte in self.config.ignorar_diretorios
                for parte in caminho.parts
            ):
                continue

            if (
                caminho.suffix.lower()
                not in self.config.extensoes_codigo
            ):
                continue

            arquivos.append(caminho)

        return arquivos[
            :self.config.max_arquivos_contexto
        ]

    def estrutura(self) -> str:

        linhas = []

        for arquivo in self.listar_arquivos():

            try:

                relativo = arquivo.relative_to(
                    self.config.raiz_projeto
                )

            except ValueError:

                relativo = arquivo

            linhas.append(
                str(relativo)
            )

        if not linhas:

            return (
                "Nenhum arquivo de cÃ³digo "
                "foi encontrado."
            )

        return "\n".join(
            linhas
        )

    def ler_arquivo(
        self,
        caminho: Path,
    ) -> str:

        try:

            return caminho.read_text(
                encoding="utf-8",
                errors="replace",
            )

        except Exception as erro:

            return (
                f"[ERRO AO LER ARQUIVO: {erro}]"
            )

    def contexto(self) -> str:

        partes = []

        for arquivo in self.listar_arquivos():

            try:

                relativo = arquivo.relative_to(
                    self.config.raiz_projeto
                )

            except ValueError:

                relativo = arquivo

            conteudo = self.ler_arquivo(
                arquivo
            )

            if len(conteudo) > self.config.max_contexto_arquivo:

                conteudo = (
                    conteudo[
                        :self.config.max_contexto_arquivo
                    ]
                    + "\n\n[CONTEÃšDO TRUNCADO]"
                )

            partes.append(
                f"""
===== ARQUIVO: {relativo} =====

{conteudo}
""".strip()
            )

        if not partes:

            return (
                "Nenhum cÃ³digo disponÃ­vel "
                "para anÃ¡lise."
            )

        return "\n\n".join(
            partes
        )


# ============================================================
# ADAPTADOR DO HGM
# ============================================================

class HGMAdapter:
    """
    Adaptador real do HGM.

    A NEXUS_AI chama diretamente o DeepHat atrav?s do
    llama.cpp/llama-cli.exe.

    Cadeia:

        Coding Agent
            ?
        HGMAdapter
            ?
        llama-cli.exe
            ?
        DeepHat GGUF
            ?
        JSON
    """

    LLAMA_CLI = Path(
        r"C:\Users\washi\llama.cpp\build\bin\Release\llama-cli.exe"
    )

    MODELO = Path(
        r"F:\NEXUS\models\DeepHat\DeepHat-V1-7B.Q4_K_M.gguf"
    )

    CONTEXTO = 4096
    TOKENS = 4096
    GPU_LAYERS = 99
    TEMPERATURA = 0.15

    def __init__(self):
        self._validar_instalacao()

    def _validar_instalacao(self):
        if not self.LLAMA_CLI.exists():
            raise RuntimeError(
                "llama-cli.exe n?o encontrado:\n"
                f"{self.LLAMA_CLI}"
            )

        if not self.MODELO.exists():
            raise RuntimeError(
                "Modelo DeepHat n?o encontrado:\n"
                f"{self.MODELO}"
            )

    def gerar(self, prompt: str) -> str:
        """
        Envia o prompt para o DeepHat.

        Prompts pequenos usam -p.
        Prompts grandes usam stdin para evitar WinError 206
        causado pelo limite de tamanho dos argumentos do Windows.
        """

        comando = [
            str(self.LLAMA_CLI),
            "-m",
            str(self.MODELO),
            "-ngl",
            str(self.GPU_LAYERS),
            "-c",
            str(self.CONTEXTO),
            "-n",
            str(self.TOKENS),
            "--temp",
            str(self.TEMPERATURA),
            "-st",
            "--simple-io",
            "--no-display-prompt",
            "--no-show-timings",
            "--chat-template-file",
            str(
                Path(
                    "laboratorio_evolucao/hgm_test_template.jinja"
                ).resolve()
            ),
            "-jf",
            str(
                Path(
                    "laboratorio_evolucao/hgm_schema.json"
                ).resolve()
            ),
        ]

        if len(prompt) <= 4000:
            comando.extend([
                "-p",
                prompt,
            ])
            entrada = None
        else:
            entrada = prompt

        try:
            processo = subprocess.run(
                comando,
                cwd=self.LLAMA_CLI.parent,
                input=entrada,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=300,
            )

        except subprocess.TimeoutExpired as erro:
            raise RuntimeError(
                "DeepHat excedeu o tempo limite de 300 segundos."
            ) from erro

        except Exception as erro:
            raise RuntimeError(
                f"Falha ao executar o DeepHat: {erro}"
            ) from erro

        stdout = processo.stdout or ""
        stderr = processo.stderr or ""

        if processo.returncode != 0:
            raise RuntimeError(
                "DeepHat retornou c?digo de erro "
                f"{processo.returncode}.\n\n"
                f"STDOUT:\n{stdout[-5000:]}\n\n"
                f"STDERR:\n{stderr[-5000:]}"
            )

        if not stdout.strip():
            raise RuntimeError(
                "DeepHat n?o retornou nenhuma resposta."
            )

        return stdout.strip()


# ============================================================
# INTERPRETADOR
# ============================================================

class InterpretadorCodigo:
    """Transforma a resposta JSON do HGM em um plano."""

    def extrair_json(
        self,
        texto: str,
    ) -> Dict[str, Any]:

        texto = texto.strip()

        texto = re.sub(
            r"^```(?:json)?\s*",
            "",
            texto,
            flags=re.IGNORECASE,
        )

        texto = re.sub(
            r"\s*```$",
            "",
            texto,
        )

        try:

            resultado = json.loads(
                texto
            )

            if not isinstance(
                resultado,
                dict,
            ):

                raise RuntimeError(
                    "O HGM retornou JSON, "
                    "mas nÃ£o retornou um objeto."
                )

            return resultado

        except json.JSONDecodeError:
            pass

        inicio = texto.find("{")
        fim = texto.rfind("}")

        if inicio >= 0 and fim > inicio:

            trecho = texto[
                inicio: fim + 1
            ]

            try:

                resultado = json.loads(
                    trecho
                )

                if not isinstance(
                    resultado,
                    dict,
                ):

                    raise RuntimeError(
                        "O JSON retornado pelo HGM "
                        "nÃ£o Ã© um objeto."
                    )

                return resultado

            except json.JSONDecodeError as erro:

                raise RuntimeError(
                    "HGM retornou JSON invÃ¡lido: "
                    f"{erro}"
                )

        raise RuntimeError(
            "HGM nÃ£o retornou JSON vÃ¡lido."
        )


# ============================================================
# SISTEMA DE ARQUIVOS
# ============================================================

class SistemaArquivos:

    TIPOS_PERMITIDOS = (
        "criar",
        "modificar",
    )

    def __init__(
        self,
        raiz: Path,
    ):
        self.raiz = raiz

    def caminho_seguro(
        self,
        arquivo: str,
    ) -> Path:

        if not isinstance(
            arquivo,
            str,
        ) or not arquivo.strip():

            raise RuntimeError(
                "Caminho de arquivo invÃ¡lido."
            )

        caminho = (
            self.raiz / arquivo
        ).resolve()

        raiz = self.raiz.resolve()

        try:

            caminho.relative_to(
                raiz
            )

        except ValueError:

            raise RuntimeError(
                "O HGM tentou acessar "
                f"fora da NEXUS: {arquivo}"
            )

        return caminho

    def aplicar(
        self,
        acoes: List[Dict[str, Any]],
    ) -> List[str]:

        if not isinstance(
            acoes,
            list,
        ):

            raise RuntimeError(
                "O campo 'acoes' deve ser uma lista."
            )

        alteracoes = []

        for acao in acoes:

            if not isinstance(
                acao,
                dict,
            ):

                raise RuntimeError(
                    "Cada aÃ§Ã£o deve ser um objeto JSON."
                )

            tipo = acao.get(
                "tipo"
            )

            arquivo = acao.get(
                "arquivo"
            )

            codigo = acao.get(
                "codigo"
            )

            if not arquivo:

                raise RuntimeError(
                    "AÃ§Ã£o sem arquivo."
                )

            if tipo not in self.TIPOS_PERMITIDOS:

                raise RuntimeError(
                    f"AÃ§Ã£o nÃ£o permitida: {tipo}"
                )

            if codigo is None:

                raise RuntimeError(
                    f"{arquivo} nÃ£o possui cÃ³digo."
                )

            caminho = self.caminho_seguro(
                arquivo
            )

            caminho.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            caminho.write_text(
                str(codigo),
                encoding="utf-8",
            )

            alteracoes.append(
                arquivo
            )

        return alteracoes


# ============================================================
# SNAPSHOT
# ============================================================

class SnapshotProjeto:

    def __init__(
        self,
        raiz: Path,
    ):
        self.raiz = raiz

        self.snapshot_dir = (
            raiz.parent
            / ".nexus_hgm_snapshots"
        )

    def criar(self) -> Path:

        self.snapshot_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        destino = (
            self.snapshot_dir
            / f"snapshot_{int(time.time() * 1000)}"
        )

        shutil.copytree(
            self.raiz,
            destino,
            ignore=shutil.ignore_patterns(
            ".git",
    ".venv",
    "venv",
    ".venv_tts",
    "f5venv",
    "venv_backup",
    "__pycache__",
    ".pytest_cache",
    "logs",
    ".nexus_hgm_snapshots",
    "*.pyc",
    "*.pyo",
    "*.dll",
),
        )

        return destino

    def restaurar(
        self,
        snapshot: Path,
    ):

        if not snapshot.exists():

            raise RuntimeError(
                "Snapshot nÃ£o encontrado: "
                f"{snapshot}"
            )

        itens_ignorados = (
         ".git",
    ".venv",
    "venv",
    ".venv_tts",
    "f5venv",
    "venv_backup",
    "__pycache__",
    ".pytest_cache",
    "logs",
    ".nexus_hgm_snapshots",
    "laboratorio_evolucao",
    "coding_agent.py",
)

        for item in self.raiz.iterdir():

            if item.name in itens_ignorados:
                continue

            if item.is_dir():

                shutil.rmtree(
                    item
                )

            else:

                item.unlink()

        for item in snapshot.iterdir():

            destino = (
                self.raiz / item.name
            )

            if item.is_dir():

                shutil.copytree(
                    item,
                    destino,
                )

            else:

                shutil.copy2(
                    item,
                    destino,
                )


# ============================================================
# EXECUTOR
# ============================================================

class ExecutorProjeto:
    """
    Valida o cÃ³digo modificado.

    Faz compilaÃ§Ã£o dos Python alterados e verifica
    tambÃ©m o main.py.
    """

    def __init__(
        self,
        config: ConfiguracaoHGM,
    ):
        self.config = config

    def executar(
        self,
        arquivos_alterados: Optional[
            List[str]
        ] = None,
    ) -> tuple[bool, str]:

        resultados = []

        if arquivos_alterados:

            arquivos_python = [
                arquivo
                for arquivo in arquivos_alterados
                if arquivo.lower().endswith(".py")
            ]

            for arquivo in arquivos_python:

                caminho = (
                    self.config.raiz_projeto
                    / arquivo
                )

                processo = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "py_compile",
                        str(caminho),
                    ],
                    cwd=self.config.raiz_projeto,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=self.config.timeout_execucao,
                )

                saida = (
                    processo.stdout
                    + "\n"
                    + processo.stderr
                ).strip()

                resultados.append(
                    f"[py_compile {arquivo}]\n"
                    f"{saida}"
                )

                if processo.returncode != 0:

                    return (
                        False,
                        "\n\n".join(
                            resultados
                        ),
                    )

        main = (
            self.config.raiz_projeto
            / "main.py"
        )

        if main.exists():

            processo = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "py_compile",
                    str(main),
                ],
                cwd=self.config.raiz_projeto,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.config.timeout_execucao,
            )

            saida = (
                processo.stdout
                + "\n"
                + processo.stderr
            ).strip()

            resultados.append(
                f"[py_compile main.py]\n"
                f"{saida}"
            )

            if processo.returncode != 0:

                return (
                    False,
                    "\n\n".join(
                        resultados
                    ),
                )

        return (
            True,
            "\n\n".join(
                resultados
            )
            or "CÃ³digo validado.",
        )


# ============================================================
# CODING AGENT
# ============================================================

class CodingAgentProfissional:

    def __init__(
        self,
        config: Optional[
            ConfiguracaoHGM
        ] = None,
    ):

        self.config = (
            config
            or ConfiguracaoHGM()
        )

        # =====================================================
        # NORMALIZA??O DOS CAMINHOS DO HGM
        # =====================================================
        self.config.raiz_projeto = (
            self.config.raiz_projeto.resolve()
        )

        self.config.memoria_arquivo = (
            self.config.raiz_projeto
            / self.config.memoria_arquivo
        ).resolve()

        self.config.log_arquivo = (
            self.config.raiz_projeto
            / self.config.log_arquivo
        ).resolve()

        # Garante que mem?ria e logs existam.
        self.config.memoria_arquivo.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.config.log_arquivo.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.logger = (
            self._configurar_logger()
        )

        self.leitor = (
            LeitorProjeto(
                self.config
            )
        )

        self.memoria = (
            MemoriaHGM(
                self.config.memoria_arquivo
            )
        )

        self.documento = (
            DocumentoEvolucao(
                self.config.raiz_projeto
                / self.config.documento_evolucao
            )
        )

        self.hgm = HGMAdapter()

        self.arquivos = (
            SistemaArquivos(
                self.config.raiz_projeto
            )
        )

        self.snapshot = (
            SnapshotProjeto(
                self.config.raiz_projeto
            )
        )

        self.executor = (
            ExecutorProjeto(
                self.config
            )
        )

    # --------------------------------------------------------
    # LOGGER
    # --------------------------------------------------------

    def _configurar_logger(self):

        self.config.log_arquivo.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        logger = logging.getLogger(
            "NEXUS_HGM"
        )

        logger.setLevel(
            logging.INFO
        )

        if not logger.handlers:

            handler = logging.FileHandler(
                self.config.log_arquivo,
                encoding="utf-8",
            )

            handler.setFormatter(
                logging.Formatter(
                    "%(asctime)s | "
                    "%(levelname)s | "
                    "%(message)s"
                )
            )

            logger.addHandler(
                handler
            )

        return logger

    # --------------------------------------------------------
    # PROMPT EVOLUTIVO
    # --------------------------------------------------------

    def _criar_prompt(
        self,
        objetivo: str,
    ) -> str:

        regras_evolucao = (
            self.documento.carregar()
        )

        aprendizado = (
            self.memoria.contexto_aprendizado(
                objetivo=objetivo,
                limite=self.config.max_experiencias_memoria,
            )
        )

        estrutura = (
            self.leitor.estrutura()
        )

        contexto = (
            self.leitor.contexto()
        )

        return f"""
VocÃª Ã© o HGM, motor de evoluÃ§Ã£o da NEXUS_AI.

VocÃª nÃ£o estÃ¡ executando um exercÃ­cio artificial.

VocÃª estÃ¡ trabalhando no desenvolvimento real da NEXUS_AI.

============================================================
OBJETIVO DESTE CICLO
============================================================

{objetivo}

============================================================
DIRETRIZES DE EVOLUÃ‡ÃƒO DA NEXUS
============================================================

{regras_evolucao}

============================================================
MEMÃ“RIA EVOLUTIVA
============================================================

{aprendizado}

A memÃ³ria acima representa experiÃªncias reais de ciclos
anteriores.

As experiÃªncias com maior relevÃ¢ncia para o objetivo atual
devem receber maior atenÃ§Ã£o.

NÃ£o trate a memÃ³ria como simples histÃ³rico.

Extraia dela conhecimento reutilizÃ¡vel.

Se um erro jÃ¡ aconteceu e for relevante,
evite repetir a mesma falha.

Se uma soluÃ§Ã£o jÃ¡ funcionou,
use-a como conhecimento prÃ©vio.

Se houver padrÃµes entre experiÃªncias,
identifique esses padrÃµes.

Se uma experiÃªncia revelar uma melhoria arquitetural,
considere essa melhoria.

============================================================
ESTRUTURA ATUAL
============================================================

{estrutura}

============================================================
CÃ“DIGO ATUAL
============================================================

{contexto}

============================================================
MISSÃƒO
============================================================

Investigue o objetivo usando:

1. as regras de nexus_evolution.md;
2. a memÃ³ria evolutiva relevante;
3. o estado atual da NEXUS;
4. os erros e soluÃ§Ãµes anteriores.

Depois determine a menor evoluÃ§Ã£o REAL necessÃ¡ria
para aproximar a NEXUS_AI do objetivo.

NÃ£o crie cÃ³digo apenas para demonstrar que o HGM funciona.

NÃ£o crie testes infantis ou artificiais sem relaÃ§Ã£o
com a evoluÃ§Ã£o solicitada.

NÃ£o crie mÃ©tricas apenas por criar mÃ©tricas.

Crie ou modifique cÃ³digo que produza uma capacidade real
na NEXUS_AI.

Quando uma capacidade jÃ¡ existir parcialmente,
melhore a implementaÃ§Ã£o existente em vez de criar
um sistema paralelo.

NÃ£o apague arquivos.

Quando modificar um arquivo existente,
forneÃ§a o conteÃºdo COMPLETO atualizado.

Quando criar um arquivo novo,
forneÃ§a o conteÃºdo COMPLETO.

NÃ£o altere arquivos que nÃ£o sejam necessÃ¡rios
para atingir o objetivo.

============================================================
MEMÃ“RIA COMO MECANISMO DE EVOLUÃ‡ÃƒO
============================================================

Toda tentativa deve gerar uma experiÃªncia.

Uma experiÃªncia deve responder:

- O que a NEXUS tentou fazer?
- O que aconteceu?
- Qual erro apareceu?
- Qual foi a causa?
- Qual soluÃ§Ã£o funcionou?
- O que foi aprendido?
- Como esse conhecimento poderÃ¡ ser reutilizado?

O aprendizado deve ser Ãºtil para ciclos futuros.

============================================================
RESPOSTA
============================================================

Responda SOMENTE com JSON vÃ¡lido:

{{
    "objetivo": "objetivo da evoluÃ§Ã£o",
    "analise": "anÃ¡lise tÃ©cnica do problema",
    "aprendizado_utilizado": [
        "conhecimento anterior relevante"
    ],
    "acoes": [
        {{
            "tipo": "criar",
            "arquivo": "caminho/arquivo.py",
            "codigo": "cÃ³digo completo"
        }},
        {{
            "tipo": "modificar",
            "arquivo": "caminho/arquivo.py",
            "codigo": "cÃ³digo completo atualizado"
        }}
    ],
    "explicacao": "explicaÃ§Ã£o objetiva da evoluÃ§Ã£o realizada"
}}

Se nenhuma alteraÃ§Ã£o real for necessÃ¡ria,
retorne uma lista de aÃ§Ãµes vazia.

NÃ£o invente arquivos sem necessidade.

NÃ£o modifique nexus_evolution.md apenas para registrar
o resultado do ciclo.

NÃ£o modifique coding_agent.py apenas para produzir
uma alteraÃ§Ã£o artificial.

O objetivo Ã© fazer a NEXUS evoluir de verdade.


============================================================
CONTRATO DE SAIDA DO HGM
============================================================

ATENCAO: sua resposta sera lida automaticamente por um
programa Python.

A resposta inteira DEVE ser um unico objeto JSON valido.

NAO escreva nenhuma explicacao fora do JSON.
NAO escreva texto antes do JSON.
NAO escreva texto depois do JSON.
NAO use Markdown.
NAO use ```json.
NAO use ```.

Responda exatamente neste formato:

{{
  "objetivo": "objetivo da evolucao",
  "analise": "analise tecnica",
  "aprendizado_utilizado": [],
  "acoes": [
    {{
      "tipo": "criar",
      "arquivo": "caminho/arquivo.py",
      "codigo": "conteudo completo do arquivo"
    }}
  ],
  "explicacao": "explicacao objetiva"
}}

Se for necessario modificar um arquivo existente, use:

{{
  "tipo": "modificar",
  "arquivo": "caminho/arquivo.py",
  "codigo": "conteudo completo atualizado"
}}

Se nenhuma alteracao for necessaria:

"acoes": []

IMPORTANTE:
A resposta sera passada diretamente para json.loads().
Portanto, qualquer texto fora do objeto JSON fara o ciclo falhar.

Sua resposta FINAL deve comecar com {{ e terminar com }}.

RESPONDA SOMENTE COM JSON.

""".strip()

    # --------------------------------------------------------
    # EXTRAIR APRENDIZADO
    # --------------------------------------------------------

    def _extrair_aprendizado(
        self,
        objetivo: str,
        sucesso: bool,
        resultado: str,
        erro: str,
        plano: Optional[
            Dict[str, Any]
        ] = None,
    ) -> str:

        if plano:

            aprendizado = plano.get(
                "aprendizado_utilizado",
                [],
            )

            if aprendizado:

                if isinstance(
                    aprendizado,
                    list,
                ):

                    return (
                        "Conhecimentos utilizados: "
                        + " | ".join(
                            str(item)
                            for item in aprendizado
                        )
                    )

                return str(
                    aprendizado
                )

        if sucesso:

            return (
                "A alteraÃ§Ã£o relacionada ao objetivo "
                "foi validada tecnicamente. "
                "O prÃ³ximo ciclo pode reutilizar "
                "essa experiÃªncia como ponto de partida."
            )

        return (
            "A tentativa falhou. "
            "O erro deve ser analisado no prÃ³ximo ciclo "
            "antes de repetir a mesma estratÃ©gia."
        )

    # --------------------------------------------------------
    # ENSINAR A MEMÃ“RIA DA NEXUS
    # --------------------------------------------------------

    def _ensinar_memoria_nexus(
        self,
        experiencia: ExperienciaHGM,
    ):

        conhecimento = (
            "EXPERIÃŠNCIA EVOLUTIVA DA NEXUS_AI\n"
            f"Objetivo: {experiencia.objetivo}\n"
            f"Sucesso: {experiencia.sucesso}\n"
            f"Arquivos: {experiencia.alteracoes}\n"
            f"Resultado: {experiencia.resultado}\n"
            f"Erro: {experiencia.erro}\n"
            f"Aprendizado: {experiencia.aprendizado}\n"
        )

        try:

            from memoria.memoria_txtai import (
                memoria_txtai
            )

            memoria_txtai.adicionar(
                conhecimento
            )

            self.logger.info(
                "ExperiÃªncia enviada para a memÃ³ria TXT-AI."
            )

        except Exception as erro:

            self.logger.warning(
                "MemÃ³ria TXT-AI indisponÃ­vel: %s",
                erro,
            )

    # --------------------------------------------------------
    # EVOLUÃ‡ÃƒO
    # --------------------------------------------------------

    def evoluir(
        self,
        objetivo: str,
    ) -> ExperienciaHGM:

        inicio = time.time()

        self.logger.info(
            "Iniciando ciclo HGM: %s",
            objetivo,
        )

        snapshot = (
            self.snapshot.criar()
        )

        alteracoes = []

        try:

            # =================================================
            # 1. HGM RECEBE ESTADO + MEMÃ“RIA
            # =================================================

            prompt = (
                self._criar_prompt(
                    objetivo
                )
            )

            resposta = (
                self.hgm.gerar(
                    prompt
                )
            )

            print("\n===== RESPOSTA BRUTA DO DEEPHAT =====")
            print(resposta)
            print("===== FIM DA RESPOSTA DO DEEPHAT =====\n")

            # =================================================
            # 2. HGM PRODUZ PLANO
            # =================================================

            plano = (
                InterpretadorCodigo()
                .extrair_json(
                    resposta
                )
            )

            acoes = plano.get(
                "acoes",
                [],
            )

            # =================================================
            # 3. NENHUMA ALTERAÃ‡ÃƒO
            # =================================================

            if not acoes:

                aprendizado = (
                    "O HGM analisou o objetivo e concluiu "
                    "que nenhuma alteraÃ§Ã£o de cÃ³digo era "
                    "necessÃ¡ria neste ciclo."
                )

                experiencia = (
                    ExperienciaHGM(
                        objetivo=objetivo,
                        alteracoes=[],
                        sucesso=True,
                        resultado=(
                            plano.get(
                                "explicacao",
                                "Nenhuma alteraÃ§Ã£o realizada.",
                            )
                        ),
                        erro="",
                        aprendizado=aprendizado,
                        duracao=time.time() - inicio,
                    )
                )

                self.memoria.salvar_experiencia(
                    experiencia
                )

                self._ensinar_memoria_nexus(
                    experiencia
                )

                return experiencia

            # =================================================
            # 4. APLICAR EVOLUÃ‡ÃƒO
            # =================================================

            alteracoes = (
                self.arquivos.aplicar(
                    acoes
                )
            )

            self.logger.info(
                "Arquivos modificados: %s",
                alteracoes,
            )

            # =================================================
            # 5. VALIDAR
            # =================================================

            sucesso, resultado = (
                self.executor.executar(
                    alteracoes
                )
            )

            # =================================================
            # 6. APRENDER
            # =================================================

            aprendizado = (
                self._extrair_aprendizado(
                    objetivo=objetivo,
                    sucesso=sucesso,
                    resultado=resultado,
                    erro=(
                        ""
                        if sucesso
                        else resultado
                    ),
                    plano=plano,
                )
            )

            experiencia = (
                ExperienciaHGM(
                    objetivo=objetivo,
                    alteracoes=alteracoes,
                    sucesso=sucesso,
                    resultado=resultado,
                    erro=(
                        ""
                        if sucesso
                        else resultado
                    ),
                    aprendizado=aprendizado,
                    duracao=time.time() - inicio,
                )
            )

            self.memoria.salvar_experiencia(
                experiencia
            )

            self._ensinar_memoria_nexus(
                experiencia
            )

            # =================================================
            # 7. FALHA â†’ ROLLBACK
            # =================================================

            if not sucesso:

                self.snapshot.restaurar(
                    snapshot
                )

                self.logger.warning(
                    "Falha detectada. "
                    "AlteraÃ§Ãµes revertidas."
                )

            else:

                self.logger.info(
                    "EvoluÃ§Ã£o validada com sucesso."
                )

            return experiencia

        except Exception as erro:

            texto_erro = str(
                erro
            )

            self.logger.exception(
                "Erro durante ciclo HGM."
            )

            try:

                self.snapshot.restaurar(
                    snapshot
                )

            except Exception as rollback_error:

                texto_erro += (
                    "\nErro no rollback: "
                    f"{rollback_error}"
                )

            aprendizado = (
                "A execuÃ§Ã£o do ciclo falhou antes "
                "da validaÃ§Ã£o completa. "
                "O erro foi preservado para anÃ¡lise "
                "em ciclos futuros."
            )

            experiencia = (
                ExperienciaHGM(
                    objetivo=objetivo,
                    alteracoes=alteracoes,
                    sucesso=False,
                    resultado="",
                    erro=texto_erro,
                    aprendizado=aprendizado,
                    duracao=time.time() - inicio,
                )
            )

            self.memoria.salvar_experiencia(
                experiencia
            )

            self._ensinar_memoria_nexus(
                experiencia
            )

            return experiencia


# ============================================================
# INTERFACE DA NEXUS
# ============================================================

_agente: Optional[
    CodingAgentProfissional
] = None


def obter_agente():

    global _agente

    if _agente is None:

        _agente = (
            CodingAgentProfissional()
        )

    return _agente


def evoluir_nexus(
    objetivo: str,
) -> Dict[str, Any]:

    agente = obter_agente()

    experiencia = (
        agente.evoluir(
            objetivo
        )
    )

    return experiencia.to_dict()


def aprender_e_evoluir(
    objetivo: str,
) -> str:

    resultado = (
        evoluir_nexus(
            objetivo
        )
    )

    if resultado["sucesso"]:

        return (
            "HGM completou o ciclo de evoluÃ§Ã£o.\n"
            f"Arquivos modificados: "
            f"{resultado['alteracoes']}\n"
            f"Aprendizado: "
            f"{resultado['aprendizado']}"
        )

    return (
        "HGM encontrou uma falha durante a evoluÃ§Ã£o.\n"
        f"Erro: {resultado['erro']}\n"
        f"Aprendizado registrado: "
        f"{resultado['aprendizado']}"
    )


# ============================================================
# EXECUÃ‡ÃƒO DIRETA
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("ðŸ§¬ NEXUS_AI â€” MOTOR HGM DE EVOLUÃ‡ÃƒO")
    print("=" * 70)

    objetivo = input(
        "\nO que o HGM deve evoluir na NEXUS?\n> "
    ).strip()

    if not objetivo:

        print(
            "Nenhum objetivo informado."
        )

        sys.exit(1)

    try:

        resultado = (
            aprender_e_evoluir(
                objetivo
            )
        )

        print()
        print(resultado)

    except Exception as erro:

        print()
        print(
            f"âŒ Erro no motor HGM: {erro}"
        )

        sys.exit(1)


