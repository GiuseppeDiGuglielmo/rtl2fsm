module two (input clk, input rst, input a, input b, input x, output reg p, output reg q, output reg z);
	localparam A0 = 1'b0, A1 = 1'b1;
	localparam [1:0] B0 = 0, B1 = 1, B2 = 2;
	reg sa; reg [1:0] sb;
	always @(posedge clk) if (rst) sa <= A0; else case (sa) A0: if (a) sa <= A1; A1: if (!a) sa <= A0; endcase
	always @(posedge clk) if (rst) sb <= B0; else case (sb) B0: if (b) sb <= B1; B1: sb <= B2; B2: if (!b) sb <= B0; default: sb <= B0; endcase
	always @* begin p = (sa == A1); q = (sb == B2); z = (sb == B1) && x; end
endmodule
