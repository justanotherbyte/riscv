import random
from enum import IntEnum

import cocotb
from cocotb.triggers import Timer
from sim import run


class AluControl(IntEnum):
    ADD = 0b0000
    SUB = 0b1000
    SLL = 0b0001
    SLT = 0b0010
    SLTU = 0b0011
    XOR = 0b0100
    SRL = 0b0101
    SRA = 0b1101
    OR = 0b0110
    AND = 0b0111


@cocotb.test
async def test_alu_addition(dut):
    src_a = random.randint(1, 100)
    src_b = random.randint(1, 100)

    dut.ctrl.value = AluControl.ADD
    dut.src_a.value = src_a
    dut.src_b.value = src_b

    await Timer(1, unit="ns")

    assert dut.result.value == src_a + src_b

    dut.ctrl.value = AluControl.SUB
    await Timer(1, unit="ns")

    assert dut.result.value == src_a - src_b

    dut.ctrl.value = AluControl.AND
    await Timer(1, unit="ns")

    assert dut.result.value == src_a & src_b

    dut.ctrl.value = AluControl.OR
    await Timer(1, unit="ns")

    assert dut.result.value == src_a | src_b

    dut.ctrl.value = AluControl.SLT
    await Timer(1, unit="ns")

    assert dut.result.value == int(src_a < src_b)


def test_alu():
    run("alu", ["alu.sv"], "test_alu")
