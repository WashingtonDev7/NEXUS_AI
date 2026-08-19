import os
import re
import time
import base64
import requests
import subprocess

# ============================================================
# NEXUS_AI — DOCUMENTÁRIO ANUNNAKI
# Voz clonada + roteiro + áudio
# ============================================================

BASE = os.path.dirname(os.path.abspath(__file__))

ENV = os.path.join(BASE, ".env")
VOICE_FILE = os.path.join(BASE, "voz_fernando", "voice_id.txt")

OUT = os.path.join(BASE, "geracoes", "documentario_anunnaki")
AUDIO_DIR = os.path.join(OUT, "audio")

os.makedirs(AUDIO_DIR, exist_ok=True)

# ============================================================
# API KEY
# ============================================================

with open(ENV, encoding="utf-8") as f:
    env = f.read()

m = re.search(r"^DASHSCOPE_API_KEY=(.*)$", env, re.M)

if not m:
    raise SystemExit("DASHSCOPE_API_KEY não encontrada.")

API_KEY = m.group(1).strip()

# ============================================================
# VOICE ID
# ============================================================

with open(VOICE_FILE, encoding="utf-8") as f:
    VOICE_ID = f.read().strip()

if not VOICE_ID:
    raise SystemExit("VOICE ID vazio.")

print("VOICE ID:")
print(VOICE_ID)
print()

# ============================================================
# API
# ============================================================

API_URL = (
    "https://dashscope-intl.aliyuncs.com/"
    "api/v1/services/aigc/multimodal-generation/generation"
)

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# ============================================================
# ROTEIRO
# ============================================================

BLOCOS = [

"""Há milhares de anos, muito antes de as grandes civilizações do mundo
erguerem seus monumentos, uma história começou a ser registrada nas antigas
terras da Mesopotâmia.

Entre rios, desertos e cidades construídas com tijolos de barro, sacerdotes
gravaram em pequenas tábuas de argila histórias sobre deuses que desciam dos
céus.

Esses seres receberam diferentes nomes ao longo das tradições antigas.

Entre os nomes mais conhecidos estão os Anunnaki.

Mas quem eram eles?

E por que uma história escrita há milhares de anos continua despertando
curiosidade até os dias de hoje?

Para compreender esse mistério, precisamos voltar no tempo.""",

"""A Mesopotâmia ficava entre os rios Tigre e Eufrates.

Foi nessa região que surgiram algumas das primeiras grandes cidades conhecidas
da história.

Uruk, Ur, Lagash e Nippur cresceram em meio a uma paisagem que parecia
impossível para a época.

Templos monumentais dominavam os centros urbanos.

Sacerdotes observavam o céu.

Escribas registravam acontecimentos.

E histórias sobre deuses eram transmitidas de geração em geração.

Os antigos mesopotâmicos acreditavam que o mundo era governado por forças
divinas.

O céu, as tempestades, a fertilidade, as guerras e até o destino dos reis
estavam ligados aos deuses.

E entre essas antigas divindades encontramos os Anunnaki.""",

"""Os textos mesopotâmicos não descrevem os Anunnaki exatamente como a cultura
popular moderna costuma retratá-los.

Essa diferença é importante.

Nas fontes antigas, os Anunnaki aparecem dentro de um complexo sistema
religioso envolvendo deuses como Anu, Enlil, Enki e outras divindades.

Eles fazem parte da mitologia mesopotâmica.

Milhares de anos depois, porém, interpretações modernas transformaram esses
personagens em algo muito diferente.

Surgiu a ideia de que os Anunnaki poderiam ter sido visitantes de outro
planeta.

Seres tecnologicamente avançados.

Uma civilização capaz de viajar pelo espaço.

E talvez até os responsáveis por acontecimentos que mudaram a história
humana.""",

"""Uma das versões mais conhecidas dessa hipótese afirma que os Anunnaki
teriam vindo de um planeta chamado Nibiru.

Segundo essa narrativa moderna, Nibiru possuiria uma órbita extremamente
longa ao redor do Sol.

Em determinado momento de seu ciclo, o planeta passaria próximo da Terra.

E seria justamente durante uma dessas aproximações que seus habitantes teriam
chegado ao nosso planeta.

Mas aqui existe uma fronteira importante entre história e especulação.

A ideia de Nibiru como planeta habitado por uma civilização extraterrestre
não é uma conclusão aceita pela arqueologia ou pela astronomia moderna.

Ela pertence principalmente a interpretações modernas dos antigos textos
mesopotâmicos.

Mesmo assim, a pergunta permanece fascinante.

Por que essas histórias continuam sobrevivendo milhares de anos depois?""",

"""Imagine a Mesopotâmia de milhares de anos atrás.

O Sol desaparece no horizonte.

As primeiras estrelas surgem.

As cidades começam a ficar silenciosas.

No topo dos templos, sacerdotes observam o céu.

Para essas pessoas, o universo não era apenas um espaço vazio.

Era um lugar habitado pelos deuses.

Cada estrela poderia representar uma divindade.

Cada movimento celeste poderia carregar algum significado.

E quando uma cultura passa milhares de anos observando o céu, inevitavelmente
surge uma pergunta.

Será que estamos sozinhos?

Essa pergunta não nasceu com os telescópios modernos.

Ela é tão antiga quanto a própria humanidade.""",

"""Existe ainda outro elemento que tornou a história dos Anunnaki tão popular.

A criação do ser humano.

Algumas interpretações modernas afirmam que os Anunnaki teriam criado ou
modificado geneticamente os seres humanos.

A hipótese ficou famosa principalmente através de autores contemporâneos que
reinterpretaram textos sumérios.

Segundo essa visão, os humanos teriam sido criados para realizar trabalhos
para os deuses.

Mas novamente precisamos separar mito de evidência histórica.

Os textos antigos realmente possuem histórias sobre criação, deuses e seres
humanos.

Porém, a interpretação extraterrestre não representa o consenso acadêmico
sobre esses documentos.

E talvez seja justamente essa mistura entre fatos reais, mitologia e
imaginação que tornou o assunto tão fascinante.""",

"""Agora precisamos olhar para outro mistério.

As pirâmides.

Do Egito à América Central, grandes monumentos foram construídos por
civilizações antigas.

Alguns possuem uma precisão impressionante.

Grandes blocos de pedra foram transportados por enormes distâncias.

Estruturas foram alinhadas com pontos específicos do horizonte.

E algumas construções parecem desafiar a imaginação moderna.

Mas isso significa que seus construtores receberam ajuda de seres de outro
mundo?

Não temos evidências científicas suficientes para afirmar isso.

Arqueólogos encontraram ferramentas, cidades, oficinas, restos de alimentos,
túmulos e milhares de objetos que ajudam a reconstruir como essas sociedades
trabalhavam.

Ainda assim, muitas perguntas continuam abertas.""",

"""Como os antigos conseguiam construir monumentos tão gigantescos?

Essa talvez seja uma pergunta mais interessante do que simplesmente afirmar
que extraterrestres fizeram isso.

Porque quando observamos as evidências arqueológicas, encontramos algo
extraordinário.

Organização.

Matemática.

Engenharia.

Conhecimento astronômico.

E principalmente uma capacidade humana de mobilizar milhares de pessoas
durante décadas.

Os antigos não possuíam máquinas modernas.

Mas possuíam algo que frequentemente esquecemos.

Tempo.

Mão de obra.

Conhecimento acumulado.

E uma sociedade inteira dedicada a construir algo que sobreviveria aos seus
próprios criadores.""",

"""Mesmo assim, existem detalhes que continuam alimentando o mistério.

Algumas estruturas antigas apresentam alinhamentos astronômicos extremamente
precisos.

Algumas cidades foram planejadas com impressionante organização.

E determinados símbolos aparecem repetidamente em diferentes culturas.

Seriam coincidências?

Seria simplesmente o resultado de povos diferentes observando o mesmo céu?

Ou existiria algum conhecimento perdido que ainda não compreendemos
completamente?

A ciência procura responder essas perguntas através de evidências.

Mas o mistério nasce justamente nos lugares onde ainda não temos todas as
respostas.""",

"""Talvez o maior mistério dos Anunnaki não seja descobrir se eles eram
alienígenas.

Talvez seja entender por que seres humanos de milhares de anos atrás olhavam
para o céu e imaginavam deuses descendo das estrelas.

Eles não possuíam telescópios.

Não conheciam galáxias distantes.

Não sabiam que existiam bilhões de estrelas apenas na nossa galáxia.

E mesmo assim olhavam para cima.

Observavam os movimentos dos planetas.

Criavam calendários.

Calculavam ciclos.

Registravam eclipses.

E transformavam o céu em histórias.""",

"""Hoje sabemos que existem bilhões de galáxias no universo observável.

Sabemos que existem milhares de planetas fora do Sistema Solar.

Sabemos que alguns deles podem possuir condições potencialmente compatíveis
com a vida.

Mas ainda não encontramos uma civilização extraterrestre confirmada.

Essa ausência de evidências não prova que estamos sozinhos.

Mas também não permite afirmar que antigos visitantes extraterrestres tenham
chegado à Terra.

É justamente nesse espaço entre o que sabemos e o que imaginamos que nascem
os grandes mistérios.""",

"""Talvez um dia encontremos sinais de vida fora da Terra.

Talvez descubramos que a vida é extremamente comum no universo.

Talvez encontremos uma civilização muito mais antiga do que a nossa.

Ou talvez a humanidade permaneça sendo, até onde conseguimos observar, uma
das poucas formas de inteligência existentes.

Se isso acontecer, uma coisa será certa.

Os antigos mesopotâmicos já haviam feito a pergunta milhares de anos antes de
nós.

Quem está lá fora?

E por que estamos aqui?""",

"""Quando observamos as ruínas da Mesopotâmia, as pirâmides do Egito e os
templos esquecidos pelo tempo, podemos sentir que estamos olhando para algo
maior do que pedras antigas.

Estamos olhando para a memória da humanidade.

Civilizações desapareceram.

Impérios caíram.

Línguas deixaram de ser faladas.

Mas algumas histórias sobreviveram.

Os Anunnaki são uma dessas histórias.

Entre deuses antigos, interpretações modernas, arqueologia e especulação
extraterrestre existe uma pergunta que permanece.

Onde termina o mito?

Onde começa a realidade?

Talvez nunca saibamos completamente.

E talvez seja exatamente por isso que continuamos olhando para o céu.""",

]

# ============================================================
# GERAR NARRAÇÃO
# ============================================================

arquivos = []

for i, texto in enumerate(BLOCOS, 1):

    print("=" * 60)
    print(f"GERANDO BLOCO {i}/{len(BLOCOS)}")
    print("=" * 60)

    data = {
        "model": "qwen3-tts-flash",
        "input": {
            "text": texto,
            "voice": VOICE_ID,
            "language_type": "Portuguese"
        }
    }

    r = requests.post(
        API_URL,
        headers=HEADERS,
        json=data,
        timeout=300
    )

    if r.status_code != 200:
        print(r.text)
        raise SystemExit(f"Falha no bloco {i}")

    result = r.json()

    audio_url = result["output"]["audio"]["url"]

    arquivo = os.path.join(
        AUDIO_DIR,
        f"parte_{i:02d}.wav"
    )

    audio = requests.get(
        audio_url,
        timeout=300
    )

    audio.raise_for_status()

    with open(arquivo, "wb") as f:
        f.write(audio.content)

    arquivos.append(arquivo)

    print("OK:", arquivo)

    time.sleep(1)

# ============================================================
# LISTA FFMPEG
# ============================================================

lista = os.path.join(
    AUDIO_DIR,
    "lista.txt"
)

with open(lista, "w", encoding="utf-8") as f:

    for arquivo in arquivos:

        caminho = os.path.abspath(arquivo)

        f.write(
            "file '" +
            caminho.replace("'", "'\\''") +
            "'\n"
        )

# ============================================================
# CONCATENAR
# ============================================================

saida = os.path.join(
    OUT,
    "narracao_final.wav"
)

print()
print("Juntando as narrações...")

cmd = [
    "ffmpeg",
    "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", lista,
    "-c:a", "pcm_s16le",
    "-ar", "24000",
    "-ac", "1",
    saida
]

resultado = subprocess.run(cmd)

if resultado.returncode != 0:
    raise SystemExit("FFmpeg falhou.")

print()
print("=" * 60)
print("NARRAÇÃO FINAL CRIADA")
print("=" * 60)
print(saida)

# ============================================================
# DURAÇÃO
# ============================================================

subprocess.run([
    "ffprobe",
    "-v", "error",
    "-show_entries",
    "format=duration",
    "-of",
    "default=noprint_wrappers=1:nokey=1",
    saida
])

print()
print("Produção de áudio concluída.")
print("Agora podemos montar as cenas visuais em cima dessa narração.")
