"""Проверки упаковки полей в машинный код."""

import unittest
from pathlib import Path

from uvm.assembler import parse_program
from uvm.machine_code import encode_program

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "specification.asm"
EXPECTED_BYTES = bytes.fromhex(
    "4D D3 02 00 00 "
    "56 19 80 03 00 "
    "1E 07 00 00 00 "
    "8C 7A 20 3C 00"
)


class EncodingTests(unittest.TestCase):
    """Проверить эталонные байты и старшие биты."""

    def test_specification_bytes(self) -> None:
        """Сверить машинный код всех команд с байтами из методички."""
        program = parse_program(EXAMPLE.read_text(encoding="utf-8"))
        self.assertEqual(encode_program(program), EXPECTED_BYTES)

    def test_high_bits_of_constant(self) -> None:
        """Сохранить старшие биты константы в пятом байте."""
        program = parse_program("r15 = 536870911")
        expected = bytes.fromhex("ED FF FF FF 3F")
        self.assertEqual(encode_program(program), expected)

    def test_high_bits_of_shift(self) -> None:
        """Сохранить биты смещения и регистра результата с индексом 15."""
        program = parse_program("r15 = r15 << mem[r15 + 65535]")
        expected = bytes.fromhex("EC FF FF FF 01")
        self.assertEqual(encode_program(program), expected)
