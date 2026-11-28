typedef enum logic [6:0] {
  BRANCH = 7'b1100011,
  STORE = 7'b0100011,
  IMMEDIATE = 7'b0010011,
  REGISTER = 7'b0110011,
  LOAD = 7'b0000011
} opcode_t;

module control_unit (
  input logic [6:0] op,
  input logic [2:0] funct3,
  input logic funct7_5,
  input logic zero,
  output logic pc_src, result_src, data_mem_WE, reg_file_WE, alu_src,
  output logic [1:0] imm_src,
  output logic [3:0] alu_ctrl
);

  opcode_t opcode;
  assign opcode = opcode_t'(op);

  assign pc_src = (opcode == BRANCH) ? (zero != funct3[0]) : 0;

  always_comb begin : compute_controls
    case (opcode) 
      REGISTER: begin
        imm_src = 'x;
        alu_src = 0;
        reg_file_WE = 1;
        data_mem_WE = 0;
        result_src = 0;
        alu_ctrl = {funct7_5, funct3};
      end
      STORE: begin
        imm_src = 2'b01;
        alu_src = 1;
        reg_file_WE = 0;
        data_mem_WE = 1;
        result_src = 'x;
        alu_ctrl = ADD;
      end
      IMMEDIATE: begin
        imm_src = 2'b00;
        alu_src = 1;
        reg_file_WE = 1;
        data_mem_WE = 0;
        result_src = 0;
        alu_ctrl = {1'b0, funct3};
      end
      BRANCH: begin
        imm_src = 2'b10;
        alu_src = 1;
        reg_file_WE = 0;
        data_mem_WE = 0;
        result_src = 'x;

        case (funct3) 
          3'b000, 3'b001: alu_ctrl = SUB;
          3'b100, 3'b101: alu_ctrl = SLT;
          3'b110, 3'b111: alu_ctrl = SLTU;
          default: alu_ctrl = 'x;
        endcase
      end
      LOAD: begin
        imm_src = 2'b00;
        alu_src = 1;
        reg_file_WE = 1;
        data_mem_WE = 0;
        result_src = 1;
        alu_ctrl = ADD;
      end
      default: begin
        imm_src = 'x;
        alu_src = 'x;
        reg_file_WE = 'x;
        data_mem_WE = 'x;
        result_src = 'x;
        alu_ctrl = 'x;
      end
    endcase
  end

endmodule
