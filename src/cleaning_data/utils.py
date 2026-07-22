import json
import logging
import os
from collections.abc import Iterator
from typing import Any, cast

import pandas as pd

logger = logging.getLogger(__name__)


# Leitura tolerante a falhas: cada linha é um objeto JSON independente. Linhas vazias,
# JSON inválido ou objetos que não sejam dict são ignorados (a regra pede que o
# processamento não aborte por um registro problemático). Faz yield em lotes de `size`
# para manter o uso de memória constante mesmo com bases de milhões de registros.
def read_jsonl_batches(path: str, size: int) -> Iterator[list[dict[str, Any]]]:
    batch: list[dict[str, Any]] = []
    skipped = 0

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                skipped += 1
                continue

            if not isinstance(obj, dict):
                skipped += 1
                continue

            batch.append(cast(dict[str, Any], obj))
            if len(batch) >= size:
                yield batch
                batch = []

    if batch:
        yield batch

    if skipped:
        logger.warning("Ignoradas %d linhas malformadas", skipped)


# Datas: toda data de saída deve estar em yyyy-MM-dd. Se o valor de origem não for uma
# data válida, o campo fica vazio (NaT -> NaN -> "" no to_csv) e a linha continua no
# arquivo. Vetorizado com pd.to_datetime para eficiência em grande volume.
def get_formated_date(column: pd.Series) -> pd.Series:
    dt = pd.to_datetime(column, format="%Y-%m-%d", errors="coerce")

    return dt.dt.strftime("%Y-%m-%d")


# Escrita incremental: cabeçalho apenas no primeiro lote (write_header), demais são
# anexados. Usa gerenciador de contexto `with`; newline="" preserva o CRLF do csv e
# evita linhas em branco no Windows. O to_csv usa QUOTE_MINIMAL (escaping RFC 4180).
def write_csv(df: pd.DataFrame, path: str, write_header: bool) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)

    mode = "w" if write_header else "a"
    with open(path, mode, encoding="utf-8", newline="") as f:
        df.to_csv(f, index=False, header=write_header)
