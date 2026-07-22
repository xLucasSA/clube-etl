from typing import Any, cast

import pandas as pd

from cleaning_data.utils import get_formated_date

# Ordem/nomes exatos das colunas de saída (em português). Usada como reindex final:
# descarta colunas extras, cria as ausentes (vazias) e garante a ordem — robusto no
# streaming, onde cada chunk pode ter um conjunto de colunas diferente.
CLUBS_COLUMNS = [
    "Id do Clube",
    "Nome",
    "Campeonato",
    "Data de Fundação",
    "Cidade",
    "Estado",
    "País",
    "Estádio",
    "Presidente",
    "Apelido",
    "Cores",
]

_RENAME = {
    "club_id": "Id do Clube",
    "name": "Nome",
    "championship": "Campeonato",
    "founding_date": "Data de Fundação",
    "city": "Cidade",
    "state": "Estado",
    "country": "País",
    "stadium": "Estádio",
    "president": "Presidente",
    "nickname": "Apelido",
    "colors": "Cores",
}

_VALID_CHAMPIONSHIPS = {"SERIE A", "SERIE B"}


def _format_colors(value: Any) -> str:
    if isinstance(value, (list, tuple)):
        items = cast("list[Any] | tuple[Any, ...]", value)
        return "|".join(str(c) for c in items if c not in (None, ""))

    # NaN / None / ausente / não-lista → campo vazio
    return ""


# colors: a lista de cores é unida em um único campo separado por | (pipe).
# Ex.: ["preto", "branco"] → preto|branco. Lista vazia ou ausente → campo vazio.
def _get_formated_colors(column: pd.Series) -> pd.Series:
    return column.apply(_format_colors)


# Filtro por campeonato: apenas clubes da Série A ou Série B. A comparação normaliza a
# entrada (caixa, acentos e espaços) para não depender da formatação da origem; o valor
# original do campo é preservado na saída.
def get_filtered_by_championship(df: pd.DataFrame) -> pd.DataFrame:
    if "championship" not in df.columns:
        return df.iloc[0:0]

    normalized = (
        df["championship"]
        .astype("string")
        .str.strip()
        .str.upper()
        .str.normalize("NFKD")
        .str.encode("ascii", "ignore")
        .str.decode("ascii")
        .str.replace(r"\s+", " ", regex=True)
    )

    return df[normalized.isin(_VALID_CHAMPIONSHIPS)].copy()


def get_cleaned_clubs_data(clubs_df: pd.DataFrame) -> pd.DataFrame:
    clubs_df = clubs_df.copy()

    if "colors" in clubs_df.columns:
        clubs_df["colors"] = _get_formated_colors(clubs_df["colors"])

    if "founding_date" in clubs_df.columns:
        clubs_df["founding_date"] = get_formated_date(clubs_df["founding_date"])

    clubs_df = clubs_df.rename(columns=_RENAME)

    return clubs_df.reindex(columns=CLUBS_COLUMNS)
