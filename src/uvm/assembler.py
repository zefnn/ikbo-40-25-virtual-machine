"""Разбор алгебраических команд ассемблера."""

import re

from .isa import Instruction, Opcode

PATTERNS = {
    Opcode.LOAD: re.compile(r"r(?P<B>[0-9]+)\s*=\s*(?P<C>[0-9]+)"),
    Opcode.READ: re.compile(
        r"r(?P<D>[0-9]+)\s*=\s*mem\[\s*r(?P<C>[0-9]+)"
        r"\s*\+\s*(?P<B>[0-9]+)\s*\]"
    ),
    Opcode.WRITE: re.compile(
        r"mem\[\s*r(?P<C>[0-9]+)\s*\]\s*=\s*r(?P<B>[0-9]+)"
    ),
    Opcode.SHIFT_LEFT: re.compile(
        r"r(?P<E>[0-9]+)\s*=\s*r(?P<C>[0-9]+)\s*<<"
        r"\s*mem\[\s*r(?P<D>[0-9]+)\s*\+\s*(?P<B>[0-9]+)\s*\]"
    ),
}


def parse_instruction(text: str) -> Instruction:
    """Преобразовать одну команду без комментария в поля УВМ."""
    for opcode, pattern in PATTERNS.items():
        match = pattern.fullmatch(text)
        if match:
            fields = sorted(match.groupdict())
            operands = tuple(int(match[field]) for field in fields)
            return Instruction(opcode, operands)

    raise ValueError(f"неизвестный синтаксис команды: {text!r}")


def parse_program(source: str) -> list[Instruction]:
    """Преобразовать исходный текст в список команд."""
    program = []
    for line_number, line in enumerate(source.splitlines(), start=1):
        command = line.partition("#")[0].strip()
        if command:
            try:
                program.append(parse_instruction(command))
            except ValueError as error:
                raise ValueError(f"строка {line_number}: {error}") from error
    return program
