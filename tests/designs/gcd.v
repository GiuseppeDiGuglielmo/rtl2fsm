// controller and datapath in one module: gcd
module gcd (input clk, input rst, input go, input [7:0] a_in, input [7:0] b_in,
            output reg [7:0] a, output done);
	localparam S_IDLE = 0, S_CMP = 1, S_SUBA = 2, S_SUBB = 3, S_DONE = 4;
	reg [2:0] st;
	reg [7:0] b;
	assign done = (st == S_DONE);
	always @(posedge clk) begin
		if (rst) st <= S_IDLE;
		else case (st)
			S_IDLE: if (go) begin a <= a_in; b <= b_in; st <= S_CMP; end
			S_CMP:  if (a == b) st <= S_DONE;
			        else if (a > b) st <= S_SUBA;
			        else st <= S_SUBB;
			S_SUBA: begin a <= a - b; st <= S_CMP; end
			S_SUBB: begin b <= b - a; st <= S_CMP; end
			S_DONE: if (!go) st <= S_IDLE;
			default: st <= S_IDLE;
		endcase
	end
endmodule
