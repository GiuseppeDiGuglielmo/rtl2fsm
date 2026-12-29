module none (input clk, input [3:0] d, output reg [3:0] q); always @(posedge clk) q <= d + 1; endmodule
