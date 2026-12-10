"""Проверки выполнения команд и модели памяти УВМ."""

import unittest

from uvm.assembler import parse_program
from uvm.interpreter import VirtualMachine
from uvm.machine_code import encode_program


class InterpreterTests(unittest.TestCase):
    """Проверить память, загрузку, чтение и запись."""

    def test_read_and_write(self) -> None:
        """Прочитать по базе со смещением и записать в другой адрес."""
        program = parse_program(
            "r3 = 202\nr8 = 361\nmem[r3] = r8\n"
            "r12 = 200\nr1 = mem[r12 + 2]\nr3 = 500\nmem[r3] = r1"
        )
        machine = VirtualMachine()
        machine.run(encode_program(program))
        self.assertEqual(machine.registers[1], 361)
        self.assertEqual(machine.snapshot(202, 202), {"202": 361})
        self.assertEqual(machine.snapshot(500, 500), {"500": 361})

    def test_empty_data(self) -> None:
        """Прочитать ноль по адресу, в который ничего не записывали."""
        program = parse_program("r1 = 18\nr1 = mem[r0 + 210]")
        machine = VirtualMachine()
        machine.run(encode_program(program))
        self.assertEqual(machine.registers[1], 0)
        expected = {"209": 0, "210": 0, "211": 0}
        self.assertEqual(machine.snapshot(209, 211), expected)

    def test_data_can_use_instruction_address(self) -> None:
        """Записать по адресу, совпадающему со смещением следующей команды."""
        program = parse_program(
            "r1 = 15\nr2 = 23\nmem[r1] = r2\nr3 = mem[r0 + 15]"
        )
        machine = VirtualMachine()
        machine.run(encode_program(program))
        self.assertEqual(machine.snapshot(15, 15), {"15": 23})
        self.assertEqual(machine.registers[3], 23)

    def test_invalid_program(self) -> None:
        """Отклонить файл с неполной командой."""
        machine = VirtualMachine()
        with self.assertRaisesRegex(ValueError, "размер программы"):
            machine.run(b"\x00")

    def test_shift_belongs_to_next_stage(self) -> None:
        """Сообщить номер команды при попытке выполнить сдвиг."""
        program = parse_program("r0=1\nr1=r0<<mem[r0+0]")
        machine = VirtualMachine()
        with self.assertRaisesRegex(ValueError, "команда 2: .*этапу 4"):
            machine.run(encode_program(program))

    def test_invalid_range(self) -> None:
        """Отклонить отрицательный и обратный диапазоны."""
        machine = VirtualMachine()
        for first, last in ((-1, 0), (3, 2)):
            with self.subTest(first=first, last=last):
                with self.assertRaisesRegex(ValueError, "диапазон"):
                    machine.snapshot(first, last)
