module light (input logic clk, input logic rst, input logic tick, input logic car,
              output logic [2:0] rgy);
	typedef enum logic [1:0] {RED, RED_YELLOW, GREEN, YELLOW} state_t;
	state_t s, n;
	always_ff @(posedge clk) if (rst) s <= RED; else s <= n;
	always_comb begin
		n = s; rgy = 3'b100;
		unique case (s)
			RED:        begin rgy = 3'b100; if (tick && car) n = RED_YELLOW; end
			RED_YELLOW: begin rgy = 3'b101; if (tick) n = GREEN; end
			GREEN:      begin rgy = 3'b010; if (tick) n = YELLOW; end
			YELLOW:     begin rgy = 3'b001; if (tick) n = RED; end
		endcase
	end
endmodule
