"""Проверки интерфейса ассемблера через запуск модуля."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "specification.asm"
SUCCESS = 0
FAILURE = 1


def run_cli(*arguments: str) -> subprocess.CompletedProcess[str]:
    """Запустить модуль УВМ и получить код возврата и оба потока."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "uvm", *arguments],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


class AssemblerCliTests(unittest.TestCase):
    """Проверить вывод полей и сообщения об ошибках."""

    def test_test_mode(self) -> None:
        """Показать четыре команды в формате A=..., B=..., C=...."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "program.bin"
            result = run_cli("assemble", str(EXAMPLE), str(output), "--test")
            self.assertFalse(output.exists())

        self.assertEqual(result.returncode, SUCCESS, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "A=13, B=10, C=361",
                "A=22, B=202, C=12, D=1",
                "A=30, B=8, C=3",
                "A=12, B=980, C=1, D=14, E=1",
            ],
        )

    def test_invalid_source(self) -> None:
        """Сообщить номер строки и завершиться с ошибкой."""
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "wrong.asm"
            source.write_text("r0 = 17\nwrong", encoding="utf-8")
            output = Path(directory) / "program.bin"
            result = run_cli("assemble", str(source), str(output), "--test")
            self.assertFalse(output.exists())

        self.assertEqual(result.returncode, FAILURE)
        self.assertIn("строка 2", result.stderr)
        self.assertEqual(result.stdout, "")
