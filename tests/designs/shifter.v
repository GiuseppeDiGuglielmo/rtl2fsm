// for --datapath: a register with three sources whose selects are different
// signals, a flag that is read by the logic that sets it, a multiplexer that
// is no register, and a submodule without its source
module shifter (input clk, input rst, input go, input left, input right,
                input [7:0] d, output reg [7:0] r, output reg odd,
                output [7:0] shown, output busy);
	localparam IDLE = 2'd0, LOAD = 2'd1, MOVE = 2'd2;
	reg [1:0] state;
	wire [7:0] swapped;
	assign busy = state != IDLE;
	assign shown = busy ? r : ~r;
	reverse u_reverse (.word(r), .out(swapped));
	always @(posedge clk)
		if (rst) begin state <= IDLE; odd <= 1'b0; end
		else begin
			odd <= odd ^ (state == MOVE);
			case (state)
				IDLE: if (go) state <= LOAD;
				LOAD: begin r <= d; state <= MOVE; end
				MOVE: begin
					(* parallel_case *)
					case (1'b1)
						left:    r <= {r[6:0], 1'b0};
						right:   r <= {1'b0, r[7:1]};
						default: r <= swapped;
					endcase
					if (!go) state <= IDLE;
				end
				default: state <= IDLE;
			endcase
		end
endmodule
