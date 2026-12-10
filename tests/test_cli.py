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
    """Проверить машинный код и сообщения об ошибках."""

    def test_test_mode(self) -> None:
        """Записать бинарник и показать размер и четыре строки байтов."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "program.bin"
            result = run_cli("assemble", str(EXAMPLE), str(output), "--test")
            self.assertEqual(
                output.read_bytes(),
                bytes.fromhex("4DD3020000 5619800300 1E07000000 8C7A203C00"),
            )

        self.assertEqual(result.returncode, SUCCESS, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "Размер бинарного файла: 20 байт",
                "0x4D, 0xD3, 0x02, 0x00, 0x00",
                "0x56, 0x19, 0x80, 0x03, 0x00",
                "0x1E, 0x07, 0x00, 0x00, 0x00",
                "0x8C, 0x7A, 0x20, 0x3C, 0x00",
            ],
        )

    def test_default_mode(self) -> None:
        """Вывести только размер при обычном запуске."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "program.bin"
            result = run_cli("assemble", str(EXAMPLE), str(output))
            self.assertTrue(output.is_file())

        self.assertEqual(result.returncode, SUCCESS, result.stderr)
        self.assertEqual(result.stdout, "Размер бинарного файла: 20 байт\n")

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
