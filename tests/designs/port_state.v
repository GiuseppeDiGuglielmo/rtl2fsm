// the state register is an output port: Yosys refuses it, --state takes it
module port_state (input clk, input rst, input req, input done,
                   output reg [1:0] state, output busy);
	localparam [1:0] IDLE = 2'd0, WORK = 2'd1, FLUSH = 2'd2;
	assign busy = (state != IDLE);
	always @(posedge clk)
		if (rst) state <= IDLE;
		else case (state)
			IDLE:  if (req) state <= WORK;
			WORK:  if (done) state <= FLUSH;
			FLUSH: state <= IDLE;
			default: state <= IDLE;
		endcase
endmodule
