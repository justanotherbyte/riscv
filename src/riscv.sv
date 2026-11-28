module riscv(input clk);
  logic [31:0] instr;
  logic reg_file_WE, data_mem_WE, zero, result_src, alu_src, pc_src;
  logic [3:0] alu_ctrl;
  logic [1:0] imm_src;
  logic [6:0] op;
  logic funct7_5;
  logic [2:0] funct3;

  assign op = instr[6:0];
  assign funct7_5 = instr[30];
  assign funct3 = instr[14:12];

  data_path data_path (.*);
  control_unit control_unit (.*);

endmodule
