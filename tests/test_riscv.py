import pathlib

import cocotb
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


def test_riscv():
    src_dir = pathlib.Path("src/")
    filenames = [f.name for f in src_dir.iterdir()]
    run("riscv", filenames, "test_riscv")
