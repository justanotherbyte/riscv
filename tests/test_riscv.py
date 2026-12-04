import pathlib

import cocotb
import pytest
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
from sim import run


async def load_program(dut, instructions: list[int], start: int = 0x0):
    for i, instr in enumerate(instructions, start=start):
        dut.data_path.ins_mem.mem[i].value = instr
        await Timer(1, unit="ns")


async def clock_tick(dut, n: int = 1):
    for _ in range(n):
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")


@cocotb.test
async def test_program_1(dut):
    program = [0x00F00393, 0x01B00413, 0x0083E233]
    await load_program(dut, program, start=0)

    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    await clock_tick(dut, 3)

    assert dut.data_path.reg_file.mem[0x4].value == 15 | 27


# x1 = x2 = 5. Each case is `branch +8` then `addi x(10+k), x0, 1`, so a taken branch skips the addi.
@cocotb.test
async def test_branches(dut):
    cases = [  # (branch, taken)
        (0x00208463, True),   # beq  x1, x2, 8
        (0x00209463, False),  # bne  x1, x2, 8
        (0x0020C463, False),  # blt  x1, x2, 8
        (0x0020D463, True),   # bge  x1, x2, 8
        (0x0020E463, False),  # bltu x1, x2, 8
        (0x0020F463, True),   # bgeu x1, x2, 8
    ]
    program = [0x00500093, 0x00500113]
    for k, (branch, _) in enumerate(cases):
        program += [branch, 0x00100013 | ((10 + k) << 7)]
    await load_program(dut, program, start=0)

    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await clock_tick(dut, 2 + sum(1 if taken else 2 for _, taken in cases))

    for k, (branch, taken) in enumerate(cases):
        assert dut.data_path.reg_file.mem[10 + k].value == (0 if taken else 1), hex(branch)


@pytest.mark.parametrize("testcase", ["test_program_1", "test_branches"])
def test_riscv(testcase: str):
    src_dir = pathlib.Path("src/")
    filenames = [f.name for f in src_dir.iterdir()]
    run("riscv", filenames, "test_riscv", testcase)
