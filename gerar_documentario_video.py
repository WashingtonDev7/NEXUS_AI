import sys
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = Path(__file__).resolve().parent

sys.path.insert(0, str(BASE))

from media.video import gerar_video


# ============================================================
# NEXUS_AI — TESTE DE GERAÇÃO PARALELA
# 10 TASKS SIMULTÂNEAS
# ============================================================

NARRACAO = BASE / "documentario_anunnaki" / "narracao_v2"
SAIDA = BASE / "documentario_anunnaki" / "videos_documentario"

SAIDA.mkdir(parents=True, exist_ok=True)

LOG = SAIDA / "producao_paralela.log"

MAX_WORKERS = 5

# TESTE: somente 10 cenas.
# Depois de validar, podemos remover este limite.
MAX_CENAS_TESTE = 10


def registrar(texto):
    print(texto, flush=True)

    with open(LOG, "a", encoding="utf-8") as f:
        f.write(texto + "\n")


# ============================================================
# PROMPTS CINEMATOGRÁFICOS
# ============================================================

TEMAS = [
    """
Ancient Mesopotamia around 2000 BCE, southern Mesopotamia near the
Euphrates, realistic historical documentary reconstruction, mud-brick
city, irrigation canals, farmers, date palms, dusty atmosphere,
natural human beings, historically plausible clothing, realistic
architecture, cinematic live-action photography, observational
documentary camera, natural sunlight, physically realistic materials,
no fantasy, no aliens, no modern objects.
""",

    """
Ancient Mesopotamian city at dawn around 2000 BCE, monumental temple,
mud-brick architecture, priests and scribes moving through the city,
clay tablets, ancient marketplace, realistic historical reconstruction,
cinematic documentary photography, natural light, atmospheric dust,
realistic people, historically plausible clothing, no fantasy,
no modern objects.
""",

    """
Ancient Mesopotamian priests studying the night sky from the top of a
ziggurat, thousands of years ago, realistic historical reconstruction,
clear stars, ancient city below, oil lamps, clay tablets, astronomical
observation, serious historical documentary aesthetic, realistic human
faces, natural materials, cinematic camera, no futuristic technology,
no aliens.
""",

    """
Ancient Mesopotamian temple interior, priests recording symbols on
wet clay tablets with reed styluses, realistic hands and clay texture,
oil lamps, wooden tables, mud-brick walls, historically plausible
clothing, documentary cinematography, natural imperfections, realistic
lighting, no fantasy, no modern objects.
""",

    """
Ancient Mesopotamian agricultural landscape beside the Euphrates,
irrigation canals, farmers working fields, reed boats on the river,
mud-brick houses in the distance, date palms, dusty atmosphere,
realistic historical documentary filmed as live action, natural
lighting, realistic textures, no fantasy, no aliens.
""",

    """
Ancient Egyptian pyramid construction site, historically grounded
reconstruction, workers moving stone blocks using plausible ancient
methods, ramps, ropes and wooden tools, dusty environment, realistic
human labor, natural sunlight, documentary cinematography, realistic
architecture and materials, no extraterrestrials, no modern machinery.
""",

    """
Ancient civilization observing the night sky, realistic historical
documentary reconstruction, people gathered around an ancient temple,
stars and planets visible overhead, oil lamps, clay tablets and
astronomical records, atmospheric night lighting, realistic people,
no spaceships, no aliens, no science fiction.
""",

    """
Cinematic journey through ancient ruins of Mesopotamia, weathered
mud-brick walls, abandoned temples, archaeological atmosphere,
wind carrying dust through ancient streets, realistic historical
documentary photography, natural sunlight, physically believable
materials, serious mysterious mood without fantasy.
""",

    """
Wide cinematic view of the ancient Euphrates landscape at sunset,
mud-brick settlements, irrigation fields, river reflecting sunlight,
farmers returning home, atmospheric dust, historically grounded
Mesopotamian reconstruction, realistic documentary photography,
natural colors, no fantasy, no modern objects.
""",

    """
Ancient human civilization looking toward the stars, historically
grounded scene, people standing outside a Mesopotamian temple at night,
vast star-filled sky, subtle mysterious atmosphere, realistic
historical documentary style, natural human anatomy, realistic
clothing and architecture, no spacecraft, no aliens.
""",

    """
Realistic archaeological excavation in ancient Mesopotamia, scholars
carefully examining clay tablets, pottery, mud-brick ruins and ancient
artifacts, historically grounded environment, documentary photography,
natural daylight, detailed physical textures, serious scientific
atmosphere, no fantasy.
""",

    """
Ancient Mesopotamian city slowly disappearing beneath time, weathered
ruins, broken mud-brick walls, abandoned temple, vegetation growing
through ancient structures, cinematic historical documentary,
realistic environmental decay, atmospheric sunlight, no fantasy.
""",

    """
Humanity standing beneath an enormous night sky, ancient Mesopotamian
settlement in the foreground, stars stretching across the horizon,
quiet reflective atmosphere, realistic historical documentary,
natural firelight, realistic people and ancient architecture,
cinematic composition, no aliens or spacecraft.
""",

    """
Final cinematic shot of ancient Mesopotamian ruins beside the
Euphrates at sunrise, ancient temple silhouettes, river mist, distant
date palms, realistic historical reconstruction, contemplative
documentary ending, natural sunlight, physically realistic materials,
subtle mystery, no fantasy, no modern objects.
"""
]


# ============================================================
# CONFIGURAÇÃO
# ============================================================

arquivos = sorted(NARRACAO.glob("bloco_*.txt"))

if not arquivos:
    raise SystemExit(
        "Nenhum bloco encontrado em "
        f"{NARRACAO}"
    )

registrar("=" * 70)
registrar("NEXUS_AI — TESTE DE PRODUÇÃO PARALELA")
registrar("=" * 70)
registrar(f"Blocos encontrados: {len(arquivos)}")
registrar(f"Workers simultâneos: {MAX_WORKERS}")
registrar(f"Limite deste teste: {MAX_CENAS_TESTE} cenas")
registrar("Resolução: 1920x1080")
registrar("Duração por cena: 15 segundos")
registrar("=" * 70)


# ============================================================
# PREPARAÇÃO DAS CENAS
# ============================================================

cenas = []

for indice, arquivo in enumerate(arquivos, 1):

    bloco_dir = SAIDA / f"bloco_{indice:03d}"
    bloco_dir.mkdir(parents=True, exist_ok=True)

    texto = arquivo.read_text(encoding="utf-8").strip()

    for cena in range(1, 6):

        arquivo_saida = (
            bloco_dir /
            f"cena_{cena:02d}.mp4"
        )

        if arquivo_saida.exists():

            registrar(
                f"⏭️ Já existe: {arquivo_saida}"
            )

            continue

        cenas.append(
            {
                "bloco": indice,
                "cena": cena,
                "texto": texto,
                "arquivo_saida": arquivo_saida
            }
        )

        if len(cenas) >= MAX_CENAS_TESTE:
            break

    if len(cenas) >= MAX_CENAS_TESTE:
        break


if not cenas:

    registrar("✅ Nenhuma cena nova para gerar.")
    raise SystemExit(0)


registrar("")
registrar(
    f"🚀 Cenas que serão geradas neste teste: "
    f"{len(cenas)}"
)
registrar(
    f"🚀 Workers: {MAX_WORKERS}"
)
registrar("")


# ============================================================
# FUNÇÃO DE GERAÇÃO
# ============================================================

def processar_cena(item):

    indice = item["bloco"]
    cena = item["cena"]
    texto = item["texto"]
    arquivo_saida = item["arquivo_saida"]

    prompt = f"""
Create a 15-second cinematic historical documentary shot.

This shot belongs to a documentary about the ancient Mesopotamian
world and the historical origins of the Anunnaki mythology.

VISUAL THEME:
{TEMAS[(indice - 1) % len(TEMAS)]}

NARRATION CONTEXT:
{texto}

SHOT {cena}/5 FOR BLOCK {indice}.

The visual must support the narration without literally displaying
modern concepts.

CAMERA:
Professional full-frame cinema camera.
Natural documentary movement.
35mm cinematic lens.
Realistic depth of field.
Natural focus transitions.
No artificial camera effects.

IMAGE:
Photorealistic live-action historical reconstruction.
Real human anatomy.
Natural skin.
Natural clothing.
Physically believable materials.
Natural atmospheric perspective.
Subtle cinematic motion.

OUTPUT:
1920x1080 Full HD.
30 fps compatible.
15 seconds.

STRICTLY AVOID:
text,
letters,
logos,
watermarks,
modern buildings,
cars,
electricity,
modern clothing,
modern tools,
science-fiction spacecraft,
aliens,
fantasy creatures,
futuristic technology,
video-game appearance,
3D-render appearance,
cartoon appearance,
painting appearance.
"""

    inicio = time.time()

    registrar(
        f"🎬 INICIANDO | "
        f"Bloco {indice} | Cena {cena}"
    )

    try:

        resultado = gerar_video(
            prompt,
            duracao=15
        )

        if resultado.get("sucesso"):

            origem = Path(
                resultado["arquivo"]
            )

            arquivo_saida.write_bytes(
                origem.read_bytes()
            )

            tempo = time.time() - inicio

            registrar(
                f"✅ CONCLUÍDA | "
                f"Bloco {indice} | Cena {cena} | "
                f"{tempo / 60:.1f} min | "
                f"{arquivo_saida}"
            )

            return True

        erro = resultado.get("erro")

        registrar(
            f"❌ FALHA | "
            f"Bloco {indice} | Cena {cena} | "
            f"{erro}"
        )

        return False

    except Exception as e:

        registrar(
            f"❌ EXCEÇÃO | "
            f"Bloco {indice} | Cena {cena} | "
            f"{e}"
        )

        return False


# ============================================================
# EXECUÇÃO PARALELA
# ============================================================

inicio_total = time.time()

registrar("🔥 DISPARANDO TASKS PARALELAS...")
registrar("")

with ThreadPoolExecutor(
    max_workers=MAX_WORKERS
) as executor:

    futuros = {
        executor.submit(
            processar_cena,
            cena
        ): cena
        for cena in cenas
    }

    concluidas = 0

    for futuro in as_completed(futuros):

        item = futuros[futuro]

        try:
            futuro.result()

        except Exception as e:

            registrar(
                f"❌ ERRO NO WORKER | "
                f"Bloco {item['bloco']} | "
                f"Cena {item['cena']} | {e}"
            )

        concluidas += 1

        registrar(
            f"📊 PROGRESSO: "
            f"{concluidas}/{len(cenas)} cenas finalizadas"
        )


tempo_total = time.time() - inicio_total


# ============================================================
# FINAL DO TESTE
# ============================================================

registrar("")
registrar("=" * 70)
registrar("TESTE DE PRODUÇÃO PARALELA CONCLUÍDO")
registrar("=" * 70)
registrar(
    f"Cenas processadas: {len(cenas)}"
)
registrar(
    f"Workers utilizados: {MAX_WORKERS}"
)
registrar(
    f"Tempo total: {tempo_total / 60:.1f} minutos"
)
registrar(
    f"Saída: {SAIDA}"
)
registrar("=" * 70)
