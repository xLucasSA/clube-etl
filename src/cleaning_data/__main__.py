import argparse

from cleaning_data.pipeline import run


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="cleaning_data",
        description="Gera clubs.csv e players.csv a partir de um JSONL de clubes.",
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        default=None,
        help="Caminho para o arquivo .jsonl de entrada. "
        "Se omitido, usa o INPUT_FILE do ambiente/.env.",
    )
    args = parser.parse_args()

    run(args.input_file)


if __name__ == "__main__":
    main()
