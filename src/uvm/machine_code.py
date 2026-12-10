"""Двоичное представление команд УВМ варианта 10."""

from .isa import OPERAND_WIDTHS, Instruction, Opcode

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



def decode_instruction(machine_code: bytes) -> Instruction:
    """Извлечь код операции и поля из пяти байт."""
    if len(machine_code) != INSTRUCTION_SIZE:
        raise ValueError(f"размер команды должен быть {INSTRUCTION_SIZE} байт")

    word = int.from_bytes(machine_code, BYTE_ORDER)
    operation = word & ((1 << OPCODE_BITS) - 1)
    try:
        opcode = Opcode(operation)
    except ValueError as error:
        raise ValueError(f"неизвестный код операции A={operation}") from error

    remaining = word >> OPCODE_BITS
    operands = []
    for width in OPERAND_WIDTHS[opcode]:
        mask = (1 << width) - 1
        operands.append(remaining & mask)
        remaining >>= width
    return Instruction(opcode, tuple(operands))
