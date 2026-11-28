typedef enum logic [3:0] {
  ADD  = 4'b0000,
  SUB  = 4'b1000,
  SLL  = 4'b0001,
  SLT  = 4'b0010,
  SLTU = 4'b0011,
  XOR  = 4'b0100,
  SRL  = 4'b0101,
  SRA  = 4'b1101,
  OR   = 4'b0110,
  AND  = 4'b0111
} alu_ctrl_t;


module alu (
  input logic [31:0] src_a,
  input logic [31:0] src_b,
  input logic [3:0] ctrl,
  output logic [31:0] result,
  output logic zero
);

  alu_ctrl_t alu_ctrl;
  assign alu_ctrl = alu_ctrl_t'(ctrl);


  // a nice outcome of the RV32I spec is that we can encode
  // the alu ctrl as {funct7_5, funct3} from the control unit
  always_comb begin : mux_alu
    case (alu_ctrl)
      ADD: result = src_a + src_b;                                // add
      SUB: result = src_a - src_b;                                // sub
      SLL: result = src_a << src_b[4:0];                          // sll
      SLT: result = {31'b0, $signed(src_a) < $signed(src_b)};     // slt
      SLTU: result = {31'b0, src_a < src_b};                       // sltu
      XOR: result = src_a ^ src_b;                                // xor
      SRL: result = src_a >> src_b[4:0];                          // srl
      SRA: result = $signed(src_a) >>> src_b[4:0];                // sra
      OR: result = src_a | src_b;                                // or
      AND: result = src_a & src_b;                                // and
      default: result = 32'b0;
    endcase
  end

  assign zero = (result == 32'b0);

endmodule
