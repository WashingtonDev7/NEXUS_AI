# NEXUS_AI v2.0

Assistente inteligente modular criado por **Washington Toscano**.

## O que mudou nesta versão

- Ciclo completo: Percepção → Compreensão → Planejamento → Execução → Avaliação → Resposta
- Módulos `percepcao.py` e `compreensao.py` implementados
- Memória melhorada (busca por palavras-chave + match exato)
- Executor mais inteligente (intenção → ação correta)
- Avaliador de confiança real
- Coletor de páginas mais robusto
- Estrutura preparada para voz, visão e ferramentas
- Código mais limpo e organizado

## Requisitos

- Python 3.10+
- Ollama instalado e rodando (`ollama serve`)
- Modelo recomendado: `llama3.2:3b` (ou outro que você preferir)

```bash
# Instalar dependências
pip install -r requirements.txt

# Baixar modelo (se ainda não tiver)
ollama pull llama3.2:3b
```

## Como rodar

```bash
cd ENVIAR_NEXUS
python main.py
```

## Comandos especiais

- `sair` — encerra o programa
- `status` — mostra se o Ollama está disponível

## Exemplos de uso

```
Você: Olá, meu nome é Washington
Você: Qual meu nome?
Você: O que é inteligência artificial?
Você: Pesquisar a versão atual do Python
Você: Guarde que meu projeto favorito é a NEXUS
```

## Estrutura

```
ENVIAR_NEXUS/
├── main.py
├── cerebro/          # Cérebro (ciclo, pensamento, plano, execução...)
├── memoria/          # Memória SQLite
├── provedores/       # Ollama e roteador
├── internet/         # Busca + coleta de páginas
├── ferramentas/      # Ferramentas básicas
├── conhecimento/     # Conhecimento local
├── voz/              # Preparado para TTS/STT
├── visao/            # Preparado para visão
└── testes/
```

## Próximos passos possíveis

1. Adicionar embeddings para memória semântica de verdade
2. Implementar TTS/STT no módulo de voz
3. Adicionar mais provedores (OpenAI, Groq, etc.)
4. Interface web ou Telegram
5. Sistema de plugins em `ferramentas/`

---
Feito com dedicação para evoluir a NEXUS.
