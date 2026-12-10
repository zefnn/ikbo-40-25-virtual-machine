"""Коды операций и поля команд варианта 10."""

from dataclasses import dataclass
from enum import IntEnum


class Opcode(IntEnum):
    """Числовые значения поля A."""

    LOAD = 13
    READ = 22
    WRITE = 30
    SHIFT_LEFT = 12


REGISTER_BITS = 4
OFFSET_BITS = 16
CONSTANT_BITS = 29
MIN_OPERAND = 0
OPERAND_FIELDS = "BCDE"
OPERAND_WIDTHS = {
    Opcode.LOAD: (REGISTER_BITS, CONSTANT_BITS),
    Opcode.READ: (OFFSET_BITS, REGISTER_BITS, REGISTER_BITS),
    Opcode.WRITE: (REGISTER_BITS, REGISTER_BITS),
    Opcode.SHIFT_LEFT: (
        OFFSET_BITS, REGISTER_BITS, REGISTER_BITS, REGISTER_BITS
    ),
}


@dataclass(frozen=True)
class Instruction:
    """Команда с кодом A и операндами в порядке полей B, C, D, E."""

    opcode: Opcode
    operands: tuple[int, ...]

    def __post_init__(self) -> None:
        """Проверить количество операндов и границы полей."""
        widths = OPERAND_WIDTHS[self.opcode]
        if len(self.operands) != len(widths):
            raise ValueError(f"{self.opcode.name}: нужно полей {len(widths)}")

        for field, value, width in zip(OPERAND_FIELDS, self.operands, widths):
            limit = (1 << width) - 1
            if not MIN_OPERAND <= value <= limit:
                raise ValueError(f"поле {field}={value}: допустимо 0..{limit}")
