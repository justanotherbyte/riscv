module riscv(
  input logic clk,
  input logic sw1,
  output logic ld4,
  output logic ld5
);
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

  logic rst;
  logic pll_clk, locked;

  assign rst = !locked;

  clk_wiz_0 u_clk (
    .clk_in1(clk),
    .clk_out1(pll_clk),
    .locked(locked),
    .reset(1'b0)
  );

  logic [31:0] jump_count;

  always_ff @(posedge pll_clk) begin : debug_led
    if (rst) jump_count <= 0;
    else if (pc_src) jump_count <= jump_count + 1;
  end

  assign ld4 = jump_count[25];
  assign ld5 = sw1;

  data_path data_path (.*, .clk(pll_clk));
  control_unit control_unit (.*);

endmodule
