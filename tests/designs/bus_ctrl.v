module bus_ctrl (input clk, input rst_n, input [1:0] cmd, input ready, input err,
                 output reg [1:0] op, output reg busy, output reg ack, output reg irq);
	localparam [2:0] IDLE = 3'd0, ADDR = 3'd1, READ = 3'd2, WRITE = 3'd3,
	                 WAIT = 3'd4, FAIL = 3'd5;
	reg [2:0] state, nxt;
	always @(posedge clk or negedge rst_n)
		if (!rst_n) state <= IDLE; else state <= nxt;
	always @* begin
		nxt = state; op = 2'd0; busy = 1'b1; ack = 1'b0; irq = 1'b0;
		case (state)
			IDLE: begin busy = 1'b0; if (cmd != 2'd0) nxt = ADDR; end
			ADDR: begin op = 2'd1;
				if (cmd == 2'd1) nxt = READ;
				else if (cmd == 2'd2) nxt = WRITE;
				else nxt = IDLE; end
			READ: begin op = 2'd2; nxt = WAIT; end
			WRITE: begin op = 2'd3; nxt = WAIT; end
			WAIT: if (err) begin nxt = FAIL; irq = 1'b1; end
			      else if (ready) begin nxt = IDLE; ack = 1'b1; end
			FAIL: begin irq = 1'b1; if (cmd == 2'd0) nxt = IDLE; end
			default: nxt = IDLE;
		endcase
	end
endmodule
