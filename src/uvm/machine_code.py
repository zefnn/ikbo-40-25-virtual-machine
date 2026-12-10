"""Двоичное представление команд УВМ варианта 10."""

from .isa import OPERAND_WIDTHS, Instruction

INSTRUCTION_SIZE = 5
OPCODE_BITS = 5
BYTE_ORDER = "little"


def encode_instruction(instruction: Instruction) -> bytes:
    """Упаковать поля одной команды в пять байт."""
    word = instruction.opcode.value
    offset = OPCODE_BITS
    for value, width in zip(
        instruction.operands, OPERAND_WIDTHS[instruction.opcode]
    ):
        word |= value << offset
        offset += width
    return word.to_bytes(INSTRUCTION_SIZE, BYTE_ORDER)


def encode_program(program: list[Instruction]) -> bytes:
    """Объединить машинные команды в программу без заголовка."""
    return b"".join(encode_instruction(command) for command in program)
