"""Интерфейс командной строки УВМ."""

import argparse
from pathlib import Path

from .assembler import parse_program
from .machine_code import INSTRUCTION_SIZE, encode_program


def assemble_file(args: argparse.Namespace) -> None:
    """Собрать бинарный файл и вывести его размер и тестовые байты."""
    program = parse_program(args.source.read_text(encoding="utf-8"))
    machine_code = encode_program(program)
    size = args.output.write_bytes(machine_code)
    print(f"Размер бинарного файла: {size} байт")
    if args.test:
        for start in range(0, size, INSTRUCTION_SIZE):
            command = machine_code[start : start + INSTRUCTION_SIZE]
            print(", ".join(f"0x{byte:02X}" for byte in command))


def build_parser() -> argparse.ArgumentParser:
    """Описать параметры ассемблера."""
    parser = argparse.ArgumentParser(description="Учебная ВМ, вариант 10")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="собрать бинарный файл")
    assembler.add_argument("source", type=Path, help="исходный файл ассемблера")
    assembler.add_argument("output", type=Path, help="путь к бинарному файлу")
    assembler.add_argument(
        "--test", action="store_true", help="показать байты команд"
    )
    assembler.set_defaults(handler=assemble_file)
    return parser


def main() -> None:
    """Разобрать аргументы и выполнить выбранную команду."""
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.handler(args)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
