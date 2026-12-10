"""Интерфейс командной строки УВМ."""

import argparse
from pathlib import Path

from .assembler import parse_program
from .isa import OPERAND_FIELDS, Instruction


def format_fields(instruction: Instruction) -> str:
    """Показать поля команды в порядке из методички."""
    operands = zip(OPERAND_FIELDS, instruction.operands)
    fields = [f"A={instruction.opcode.value}"]
    fields.extend(f"{field}={value}" for field, value in operands)
    return ", ".join(fields)


def assemble_file(args: argparse.Namespace) -> None:
    """Прочитать программу и показать поля команд в тестовом режиме."""
    program = parse_program(args.source.read_text(encoding="utf-8"))
    if args.test:
        for instruction in program:
            print(format_fields(instruction))


def build_parser() -> argparse.ArgumentParser:
    """Описать параметры ассемблера."""
    parser = argparse.ArgumentParser(description="Учебная ВМ, вариант 10")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="разобрать программу")
    assembler.add_argument("source", type=Path, help="исходный файл ассемблера")
    assembler.add_argument("output", type=Path, help="путь к бинарному файлу")
    assembler.add_argument(
        "--test", action="store_true", help="показать поля команд"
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
