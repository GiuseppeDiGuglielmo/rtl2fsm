// controller and datapath in one module: the conditions are input ports,
// so that the register transfers can be simulated
module accum (input clk, input rst, input start, input stop, input [3:0] x,
              output reg [3:0] acc, output reg [1:0] count,
              output reg [3:0] history, output done);
	localparam [1:0] IDLE = 2'd0, RUN = 2'd1, DONE = 2'd2;
	reg [1:0] state;
	assign done = (state == DONE);
	always @(posedge clk)
		if (rst) begin
			state <= IDLE;
			acc <= 4'd0;
			count <= 2'd0;
			history <= 4'd0;
		end else case (state)
			IDLE: if (start) begin
				state <= RUN;
				acc <= x;
				count <= 2'd0;
			end
			RUN:
				if (stop) state <= DONE;
				else begin
					acc <= acc + x;
					count <= count + 2'd1;
					history <= {x[0], history[3:1]};
				end
			DONE: if (!start) state <= IDLE;
			default: state <= IDLE;
		endcase
endmodule
