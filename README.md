# Cleaning Data

Pipeline **ETL em lote** que lê um arquivo **JSONL** de clubes de futebol (cada linha é um
clube com sua lista de jogadores) e gera dois CSVs prontos para entrega:

- `clubs.csv` — um registro por clube (relação 1:1).
- `players.csv` — um registro por jogador (relação 1:N).

O processamento é feito em **streaming (por lotes)**, mantendo uso de memória constante mesmo
com bases de milhões de registros, e é **tolerante a registros malformados**: linhas inválidas
são descartadas e o processamento segue para as demais, sem abortar.

## Requisitos

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** para gerenciamento de dependências e execução.

## Instalação

```bash
uv sync
```

Isso cria o ambiente virtual (`.venv`), instala as dependências e o próprio pacote (expondo
o comando `cleaning-data`).

## Configuração

O caminho do arquivo de entrada pode vir por **argumento de CLI** (prioritário) ou por
**variável de ambiente**. Para usar variáveis de ambiente, copie o exemplo e edite:

```bash
cp .env.example .env
```

Variáveis reconhecidas (lidas em [`src/cleaning_data/config.py`](src/cleaning_data/config.py)):

| Variável        | Padrão                | Descrição                                                        |
| --------------- | --------------------- | ---------------------------------------------------------------- |
| `INPUT_FILE`    | *(vazio)*             | Caminho do `.jsonl` de entrada usado quando nenhum arg é passado. |
| `OUTPUT_FOLDER` | `data/output`         | Pasta onde `clubs.csv` e `players.csv` são gravados.             |
| `CHUNK_SIZE`    | `50000`               | Quantidade de registros por lote no streaming.                   |
| `LOG_LEVEL`     | `INFO`                | Nível de log (definido em config; ver observação abaixo).        |

## Uso

O caminho do arquivo de entrada é um **parâmetro opcional**. Quando informado, ele **sobrepõe**
o `INPUT_FILE` do ambiente.

```bash
# Passando o arquivo por parâmetro (recomendado para rodar com outras bases)
uv run cleaning-data data/input/sample_clubes.jsonl

# Equivalente, via módulo
uv run python -m cleaning_data data/input/sample_clubes.jsonl

# Sem parâmetro: usa o INPUT_FILE definido no .env / ambiente
uv run cleaning-data

# Ajuda
uv run cleaning-data --help
```

Os arquivos `clubs.csv` e `players.csv` são gravados em `OUTPUT_FOLDER` (por padrão
`data/output/`).

## Entrada e saída

**Entrada** — JSONL, um objeto JSON de clube por linha, contendo dados do clube e uma lista
`players`. O JSON pode trazer mais campos do que os CSVs precisam; apenas os campos abaixo
são selecionados.

**`clubs.csv`** (nesta ordem):

`Id do Clube, Nome, Campeonato, Data de Fundação, Cidade, Estado, País, Estádio, Presidente, Apelido, Cores`

**`players.csv`** (nesta ordem):

`Id do Clube, Id do Jogador, Nome, Idade, Gols, Data de Estreia, Posição, Número da Camisa`

Os CSVs saem em **UTF-8**, com **cabeçalho**, separados por **vírgula** e com escaping
**RFC 4180** (campos com vírgula/aspas/quebra de linha entre aspas duplas; aspas internas
duplicadas).

## Regras de negócio aplicadas

- **Filtro por campeonato:** apenas clubes de **Série A** ou **Série B**. A comparação ignora
  a formatação da origem (caixa, acentos e espaços).
- **Ligação 1:N:** cada jogador carrega o `club_id` do seu clube. Clube sem jogadores continua
  em `clubs.csv`, mas não gera linha em `players.csv`.
- **Cores:** lista unida por `|` (ex.: `["preto","branco"]` → `preto|branco`); lista vazia,
  ausente ou inválida → campo vazio.
- **Datas:** normalizadas para `yyyy-MM-dd`; data inválida → campo vazio (a linha permanece).
- **Campos vazios:** campos ausentes ou nulos no JSON viram campo vazio no CSV.
- **Robustez:** linhas com JSON inválido, jogadores que não sejam objetos e listas de jogadores
  malformadas são ignoradas sem interromper o processamento.

## Estrutura do projeto

```
src/cleaning_data/
├── __main__.py    # CLI (argparse) → run()
├── pipeline.py    # orquestração do streaming em lotes
├── config.py      # variáveis de ambiente
├── clubs.py       # filtro de campeonato e limpeza de clubes
├── players.py     # expansão 1:N e limpeza de jogadores
└── utils.py       # leitura JSONL em lotes, datas e escrita CSV
```

## Qualidade de código

O projeto usa **ruff** (lint + format) e **pyright** (type checking em modo `strict`).

```bash
# Dependências de desenvolvimento (incluídas no uv sync)
uv sync

# Lint
uv run ruff check src              # verifica
uv run ruff check --fix src        # corrige o que for automatizável

# Formatação
uv run ruff format src             # formata
uv run ruff format --check src     # apenas verifica (útil em CI)

# Type checking
uv run pyright src
```

Padrão esperado antes de commitar: `ruff check`, `ruff format --check` e `pyright` sem erros.

> **Observação:** `LOG_LEVEL` já é lido em `config.py`, mas o logging ainda não é inicializado
> na aplicação (as mensagens usam o comportamento padrão do `logging`). Ajustar isso é um
> próximo passo natural caso se queira controlar a verbosidade por ambiente.
