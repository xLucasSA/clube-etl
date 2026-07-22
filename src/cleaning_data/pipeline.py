import logging
import os

import pandas as pd

from cleaning_data.clubs import (
    CLUBS_COLUMNS,
    get_cleaned_clubs_data,
    get_filtered_by_championship,
)
from cleaning_data.config import CHUNK_SIZE, INPUT_FILE, OUTPUT_FOLDER
from cleaning_data.players import PLAYERS_COLUMNS, get_cleaned_players_data
from cleaning_data.utils import read_jsonl_batches, write_csv

logger = logging.getLogger(__name__)


def run(input_file: str | None = None) -> None:
    # O path recebido por CLI tem prioridade; senão cai no INPUT_FILE do ambiente.
    source = input_file or INPUT_FILE
    if not source:
        logger.error("Favor inserir um path para o input")
        return

    clubs_path = os.path.join(OUTPUT_FOLDER, "clubs.csv")
    players_path = os.path.join(OUTPUT_FOLDER, "players.csv")

    # Streaming: processa o arquivo em lotes para manter memória constante em bases
    # grandes. O cabeçalho é escrito só no primeiro lote; os demais são anexados.
    first = True
    for batch in read_jsonl_batches(source, CHUNK_SIZE):
        df = pd.DataFrame(batch)

        clubs_df = get_filtered_by_championship(df)

        # players antes de clubs: get_cleaned_players_data lê players/club_id.
        players_df = get_cleaned_players_data(clubs_df)
        clubs_out = get_cleaned_clubs_data(clubs_df)

        write_csv(clubs_out, clubs_path, first)
        write_csv(players_df, players_path, first)
        first = False

    # Nenhum lote válido: ainda assim emite os dois CSVs apenas com o cabeçalho.
    if first:
        write_csv(pd.DataFrame(columns=CLUBS_COLUMNS), clubs_path, True)
        write_csv(pd.DataFrame(columns=PLAYERS_COLUMNS), players_path, True)
