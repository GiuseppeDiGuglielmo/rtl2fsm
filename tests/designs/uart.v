// UART receiver: controller with counters in the same module, one-hot states
module uart_rx (input clk, input rst, input rx, input baud_tick,
                output reg [7:0] data, output reg valid, output reg frame_err);
	localparam [5:0] IDLE = 6'b000001, START = 6'b000010, DATA = 6'b000100,
	                 PARITY = 6'b001000, STOP = 6'b010000, ERR = 6'b100000;
	reg [5:0] state;
	reg [2:0] bitcnt;
	reg [3:0] sample;
	reg par;
	wire mid = (sample == 4'd7);
	wire last = (bitcnt == 3'd7);
	wire sample_en = baud_tick && state != IDLE;
	wire shift = baud_tick && mid && state == DATA;
	always @(posedge clk) begin
		valid <= 1'b0;
		if (rst) begin state <= IDLE; frame_err <= 1'b0; end
		else case (state)
			IDLE:   if (!rx) state <= START;
			START:  if (baud_tick && mid) state <= rx ? IDLE : DATA;
			DATA:   if (baud_tick && mid && last) state <= PARITY;
			PARITY: if (baud_tick && mid) state <= (rx == par) ? STOP : ERR;
			STOP:   if (baud_tick && mid) begin
			            if (rx) begin valid <= 1'b1; state <= IDLE; end
			            else state <= ERR;
			        end
			ERR:    begin frame_err <= 1'b1; if (rx) state <= IDLE; end
			default: state <= IDLE;
		endcase
	end
	always @(posedge clk) begin
		if (state == IDLE) sample <= 0; else if (baud_tick) sample <= sample + 1;
		if (state == START) begin bitcnt <= 0; par <= 0; end
		else if (shift) begin data <= {rx, data[7:1]}; bitcnt <= bitcnt + 1; par <= par ^ rx; end
	end
endmodule
