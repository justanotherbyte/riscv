import cocotb
import pytest
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
from sim import run
from test_alu import AluControl


async def load_program(dut, instructions: list[int], start: int = 0x0):
    for i, instr in enumerate(instructions, start=start):
        dut.ins_mem.mem[i].value = instr
        await Timer(1, unit="ns")


async def write_to_data_mem(dut, addr: int, value: int):
    dut.data_mem.mem[(addr >> 2) & 0b111111].value = value
    await Timer(1, unit="ns")


PROGRAM = [
    0xFFC4A303,  # lw x6 -4(x9) (0x1000)
    0x0064A423,  # sw x6, 8(x9) (0x1004)
    0x0062E233,  # or x4, x5, x6 (0x1008),
    0x00000463,  # beq x0, x0 +8 (0x100C),
    0x02A00213,  # addi x4, x0, 42
    0x00300113,  # addi x2, x0, 3
]


@cocotb.test
async def test_instruction_flow(dut):
    await load_program(dut, PROGRAM, start=0x1)
    await write_to_data_mem(dut, 0x2000, 0xDEADBEEF)

    dut.pc_next.value = 0x4
    dut.reg_file.mem[0x9].value = 0x2004
    dut.reg_file.mem[0x5].value = 0xCAFEBABE

    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    assert dut.prog_counter.pc.value == 0x0
    assert dut.reg_file.A1.value == 0x0
    assert dut.reg_file.RD1.value == 0x0

    # lw x6 -4(x9)

    dut.alu_ctrl.value = AluControl.ADD
    dut.imm_src.value = 0b00
    dut.reg_file_WE.value = 1
    dut.data_mem_WE.value = 0
    dut.result_src.value = 1
    dut.alu_src.value = 1

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.reg_file.RD1.value == 0x2004
    assert dut.alu_result.value == 0x2000

    assert dut.read_data.value == 0xDEADBEEF

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.reg_file.mem[0x6].value == 0xDEADBEEF

    # lw end
    # sw start

    dut.reg_file_WE.value = 0  # the sw instruction does not write to the register file.
    dut.data_mem_WE.value = 1  # the sw instruction writes to data memory.
    dut.imm_src.value = 0b01  # s-type immediate

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert (
        dut.data_mem.mem[(0x200C >> 2) & 0b111111].value == 0xDEADBEEF
    )  # 0x200C comes from 0x2004 + 8

    # sw end
    # or start

    dut.result_src.value = 0
    dut.alu_src.value = 0
    dut.data_mem_WE.value = 0
    dut.reg_file_WE.value = 1
    dut.alu_ctrl.value = AluControl.OR

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.reg_file.mem[0x4].value == 0xCAFEBABE | 0xDEADBEEF

    # or end
    # beq start

    dut.pc_src.value = 1
    dut.imm_src.value = 0b10
    dut.data_mem_WE.value = 0
    dut.reg_file_WE.value = 1
    dut.alu_ctrl.value = AluControl.ADD

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.reg_file.mem[0x4].value != 42
    assert dut.reg_file.mem[0x4].value == 0xCAFEBABE | 0xDEADBEEF

    # beq end
    # addi x2, x0, 3 start

    dut.reg_file_WE.value = 1
    dut.data_mem_WE.value = 0
    dut.pc_src.value = 0
    dut.alu_src.value = 1
    dut.alu_ctrl.value = 0b000
    dut.imm_src.value = 0b00

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.reg_file.mem[0x2].value == 3
    assert dut.alu.zero.value == 1


@pytest.mark.parametrize("testcase", ["test_instruction_flow"])
def test_data_path(testcase: str):
    run(
        "data_path",
        [
            "data_path.sv",
            "ins_mem.sv",
            "reg_file.sv",
            "pc.sv",
            "data_mem.sv",
            "alu.sv",
            "extend.sv",
        ],
        "test_data_path",
        testcase,
    )
