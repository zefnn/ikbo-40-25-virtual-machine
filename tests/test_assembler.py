"""Проверки синтаксиса и полей промежуточного представления."""

import unittest
from pathlib import Path

from uvm.assembler import parse_program

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "specification.asm"
EXPECTED_FIELDS = [
    (13, 10, 361),
    (22, 202, 12, 1),
    (30, 8, 3),
    (12, 980, 1, 14, 1),
]


class AssemblerTests(unittest.TestCase):
    """Проверить трансляцию и диагностику ошибок исходного текста."""

    def test_specification_fields(self) -> None:
        """Сверить значения A–E со всеми четырьмя эталонами."""
        source = EXAMPLE.read_text(encoding="utf-8")
        fields = [
            (command.opcode.value, *command.operands)
            for command in parse_program(source)
        ]
        self.assertEqual(fields, EXPECTED_FIELDS)

    def test_whitespace_and_comments(self) -> None:
        """Пропустить пустые строки и комментарии."""
        source = "\n  # строка комментария\n\tr15 = 0 # конец строки\r\n"
        command, = parse_program(source)
        self.assertEqual(command.operands, (15, 0))

    def test_maximum_values(self) -> None:
        """Принять наибольшие значения 4-, 16- и 29-битных полей."""
        first, second = parse_program("r15=536870911\nr15=mem[r15+65535]")
        self.assertEqual(first.operands, (15, 536870911))
        self.assertEqual(second.operands, (65535, 15, 15))

    def test_invalid_operands(self) -> None:
        """Отклонить значения, выходящие за диапазоны полей."""
        invalid = (
            ("r16 = 0", "B=16"),
            ("r0 = 536870912", "C=536870912"),
            ("r0 = mem[r0 + 65536]", "B=65536"),
            ("mem[r16] = r0", "C=16"),
            ("r0 = r16 << mem[r0 + 0]", "C=16"),
        )
        for source, field in invalid:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ValueError, field):
                    parse_program(source)

    def test_wrong_syntax_has_line_number(self) -> None:
        """Сохранить номер строки с учётом комментариев и пустых строк."""
        with self.assertRaisesRegex(ValueError, "строка 4:"):
            parse_program("# заголовок\n\nr0 = 1\nr1 = -2")
