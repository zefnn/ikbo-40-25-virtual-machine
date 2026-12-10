"""Проверки упаковки полей в машинный код."""

import unittest
from pathlib import Path

from uvm.assembler import parse_program
from uvm.machine_code import (
    INSTRUCTION_SIZE,
    decode_instruction,
    encode_program,
)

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


class DecodingTests(unittest.TestCase):
    """Проверить извлечение кода операции и операндов."""

    def test_decoding_specification_bytes(self) -> None:
        """Расшифровать четыре эталона и получить ожидаемые команды."""
        program = parse_program(EXAMPLE.read_text(encoding="utf-8"))
        offsets = range(0, len(EXPECTED_BYTES), INSTRUCTION_SIZE)
        actual = [
            decode_instruction(EXPECTED_BYTES[start : start + INSTRUCTION_SIZE])
            for start in offsets
        ]
        self.assertEqual(actual, program)

    def test_maximum_constant(self) -> None:
        """Восстановить 29-битную константу целиком."""
        command = decode_instruction(bytes.fromhex("ED FF FF FF 3F"))
        self.assertEqual(command.operands, (15, 536870911))

    def test_short_instruction(self) -> None:
        """Отклонить команду, которой не хватает байтов."""
        with self.assertRaisesRegex(ValueError, "размер команды"):
            decode_instruction(bytes.fromhex("4D D3 02 00"))

    def test_unknown_opcode(self) -> None:
        """Отклонить код операции вне спецификации."""
        expected = "неизвестный код операции A=31"
        with self.assertRaisesRegex(ValueError, expected):
            decode_instruction(bytes.fromhex("1F 00 00 00 00"))
