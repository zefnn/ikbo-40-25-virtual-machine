"""Модель УВМ и выполнение операций с регистрами и памятью."""

from .isa import REGISTER_BITS, Instruction, Opcode
from .machine_code import INSTRUCTION_SIZE, decode_instruction

REGISTER_COUNT = 1 << REGISTER_BITS
EMPTY_VALUE = 0
MIN_ADDRESS = 0
NO_REMAINDER = 0


class VirtualMachine:
    """Хранить регистры и память данных отдельно от программы."""

    def __init__(self) -> None:
        """Обнулить регистры и создать пустую память данных."""
        self.registers = [EMPTY_VALUE] * REGISTER_COUNT
        self.data: dict[int, int] = {}

    def execute(self, instruction: Instruction) -> None:
        """Выполнить одну команду загрузки, чтения или записи."""
        match instruction.opcode:
            case Opcode.LOAD:
                target, constant = instruction.operands
                self.registers[target] = constant
            case Opcode.READ:
                displacement, base, target = instruction.operands
                address = self.registers[base] + displacement
                self.registers[target] = self.data.get(address, EMPTY_VALUE)
            case Opcode.WRITE:
                source, base = instruction.operands
                self.data[self.registers[base]] = self.registers[source]
            case Opcode.SHIFT_LEFT:
                raise ValueError("выполнение сдвига относится к этапу 4")

    def run(self, program: bytes) -> None:
        """Читать пятибайтовые команды, декодировать и выполнять их."""
        if len(program) % INSTRUCTION_SIZE != NO_REMAINDER:
            raise ValueError(
                f"размер программы должен быть кратен {INSTRUCTION_SIZE}"
                " байтам"
            )

        offsets = range(0, len(program), INSTRUCTION_SIZE)
        for number, offset in enumerate(offsets, start=1):
            command = program[offset : offset + INSTRUCTION_SIZE]
            try:
                self.execute(decode_instruction(command))
            except ValueError as error:
                raise ValueError(f"команда {number}: {error}") from error

    def snapshot(self, first: int, last: int) -> dict[str, int]:
        """Вернуть ячейки между двумя адресами включительно."""
        if not MIN_ADDRESS <= first <= last:
            raise ValueError("ожидается диапазон 0 <= FIRST <= LAST")
        return {
            str(address): self.data.get(address, EMPTY_VALUE)
            for address in range(first, last + 1)
        }
