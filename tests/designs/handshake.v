// registered outputs: a pulse (ack), a flag that is kept (fail) and a code
module handshake (input clk, input rst, input req, input ok, input clr,
                  output reg ack, output reg fail, output reg [1:0] code,
                  output busy);
	localparam [1:0] IDLE = 2'd0, BUSY = 2'd1, DONE = 2'd2;
	reg [1:0] state;
	assign busy = (state == BUSY);
	always @(posedge clk) begin
		ack <= 1'b0;
		if (rst) begin
			state <= IDLE;
			fail  <= 1'b0;
			code  <= 2'd0;
		end else case (state)
			IDLE: begin
				if (clr) fail <= 1'b0;
				if (req) begin state <= BUSY; code <= 2'd1; end
			end
			BUSY:
				if (ok) begin state <= DONE; ack <= 1'b1; code <= 2'd2; end
				else if (clr) begin state <= IDLE; fail <= 1'b1; code <= 2'd3; end
			DONE: state <= IDLE;
			default: state <= IDLE;
		endcase
	end
endmodule
