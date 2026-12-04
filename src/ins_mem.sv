module ins_mem (
  input logic [31:0] A,
  input logic clk,
  input logic WE,
  input logic rst,
  input logic [31:0] WD,
  output logic [31:0] RD
);
  logic [31:0] mem [0:63];
  assign RD = mem[A[7:2]];

  logic [5:0] ins_idx = 6'b0;

  initial begin
    $readmemh("program.mem", mem);
  end

  always_ff @(posedge clk) begin : load_instructions
    if (!rst) begin
      mem[ins_idx] <= WD;
      ins_idx = ins_idx + 1;
    end 
  end

endmodule
