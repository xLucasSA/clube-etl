from collections.abc import Iterator
from typing import Any, cast

import pandas as pd

from cleaning_data.utils import get_formated_date

# Ordem/nomes exatos das colunas de saída (em português). Usada como reindex final.
PLAYERS_COLUMNS = [
    "Id do Clube",
    "Id do Jogador",
    "Nome",
    "Idade",
    "Gols",
    "Data de Estreia",
    "Posição",
    "Número da Camisa",
]

# Chaves lidas de cada jogador no JSON (só as que viram coluna de saída).
_PLAYER_SOURCE_KEYS = [
    "player_id",
    "name",
    "age",
    "goals",
    "debut_date",
    "position",
    "shirt_number",
]

_RENAME = {
    "club_id": "Id do Clube",
    "player_id": "Id do Jogador",
    "name": "Nome",
    "age": "Idade",
    "goals": "Gols",
    "debut_date": "Data de Estreia",
    "position": "Posição",
    "shirt_number": "Número da Camisa",
}

# Colunas numéricas → coerção com to_numeric (inválido vira vazio) e Int64 nullable
# (evita o sufixo ".0" e renderiza vazio para valores ausentes).
_NUMERIC_COLUMNS = ["age", "goals", "shirt_number"]


# Converte para inteiro nullable (Int64). Valor não numérico, fracionário ou infinito é
# inválido para estes campos e vira vazio, sem derrubar o processamento: um
# astype("Int64") direto sobre float não inteiro levanta TypeError (cannot safely cast).
def _to_nullable_int(column: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(column, errors="coerce")
    is_whole = numeric.mod(1).eq(0)  # inf % 1 == NaN e NaN.eq(0) == False → excluídos

    return numeric.where(is_whole).astype("Int64")


# Ligação 1:N: cada linha carrega o club_id do seu clube. Valida os tipos antes de
# montar o DataFrame: clubes sem lista de jogadores (ausente/nula/não-lista) não geram
# linha e jogadores que não sejam objeto (dict) são ignorados, sem abortar tudo.
def _iter_player_records(clubs_df: pd.DataFrame) -> Iterator[dict[str, Any]]:
    if "club_id" not in clubs_df.columns or "players" not in clubs_df.columns:
        return

    for club_id, players in zip(clubs_df["club_id"], clubs_df["players"], strict=False):
        if not isinstance(players, list):
            continue

        for player in cast(list[Any], players):
            if not isinstance(player, dict):
                continue

            player = cast(dict[str, Any], player)
            record: dict[str, Any] = {
                key: player.get(key) for key in _PLAYER_SOURCE_KEYS
            }
            record["club_id"] = club_id
            yield record


def get_cleaned_players_data(clubs_df: pd.DataFrame) -> pd.DataFrame:
    columns = ["club_id", *_PLAYER_SOURCE_KEYS]
    players_df = pd.DataFrame(_iter_player_records(clubs_df), columns=columns)

    for column in _NUMERIC_COLUMNS:
        players_df[column] = _to_nullable_int(players_df[column])

    players_df["debut_date"] = get_formated_date(players_df["debut_date"])

    players_df = players_df.rename(columns=_RENAME)

    return players_df.reindex(columns=PLAYERS_COLUMNS)
