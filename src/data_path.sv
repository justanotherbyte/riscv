module data_path(
  input logic clk,
  input logic reg_file_WE, data_mem_WE,
  input logic [1:0] imm_src,
  input logic result_src, alu_src, pc_src,
  input logic [3:0] alu_ctrl,
  input logic rst,
  output logic zero,
  output logic [31:0] instr
);
  logic [31:0] pc_next, pc, pc_plus_4, pc_target, rs1_value, alu_result, read_data, write_data, result, src_b;
  logic [31:0] imm_ext;

  assign pc_next = pc_src ? pc_target : pc_plus_4;

  program_counter prog_counter ( .pc_next(pc_next), .pc(pc), .clk(clk) );
  ins_mem ins_mem ( .A(pc), .RD(instr) );

  assign result = result_src ? read_data : alu_result;

  reg_file reg_file (
    .A1(instr[19:15]),
    .A2(instr[24:20]),
    .A3(instr[11:7]),
    .clk(clk),
    .WE3(rst ? 0 : reg_file_WE),
    .RD1(rs1_value),
    .RD2(write_data),
    .WD3(result)
  );

  extend ext (
    .imm(instr[31:7]),
    .imm_src(imm_src),
    .imm_ext(imm_ext)
  );

  assign src_b = alu_src ? imm_ext : write_data;

  alu alu (
    .src_a(rs1_value),
    .src_b(src_b),
    .ctrl(alu_ctrl),
    .result(alu_result),
    .zero(zero)
  );

  alu pc_alu (
    .src_a(pc),
    .src_b(4),
    .result(pc_plus_4),
    .ctrl(0),
    .zero()
  );

  alu pc_branch_alu (
    .src_a(pc),
    .src_b(imm_ext),
    .ctrl(0),
    .result(pc_target),
    .zero()
  );

  data_mem data_mem (
    .clk(clk),
    .WE(rst ? 0 : data_mem_WE),
    .A(alu_result),
    .WD(write_data),
    .RD(read_data)
  );

endmodule
