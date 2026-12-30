// Two instances of one controller: one machine in the netlist, two in the
// design. The second one is a level deeper.
module port_ctrl (input clk, rst, req, last,
                  output reg grant, busy);
  localparam IDLE = 2'd0, MOVE = 2'd1, DONE = 2'd2;
  reg [1:0] state, next;

  always @(posedge clk)
    if (rst) state <= IDLE;
    else     state <= next;

  always @(*) begin
    next = state;
    grant = 1'b0;
    busy = 1'b1;
    case (state)
      IDLE: begin
        busy = 1'b0;
        if (req) next = MOVE;
      end
      MOVE: begin
        grant = 1'b1;
        if (last) next = DONE;
      end
      DONE: if (!req) next = IDLE;
      default: next = IDLE;
    endcase
  end
endmodule

module lane (input clk, rst, req, last, output grant, busy);
  port_ctrl u_ctrl (.clk(clk), .rst(rst), .req(req), .last(last),
                    .grant(grant), .busy(busy));
endmodule

module two_ports (input clk, rst, input [1:0] req, last,
                  output [1:0] grant, output busy);
  wire [1:0] active;
  assign busy = |active;
  port_ctrl u_read (.clk(clk), .rst(rst), .req(req[0]), .last(last[0]),
                    .grant(grant[0]), .busy(active[0]));
  lane u_write (.clk(clk), .rst(rst), .req(req[1]), .last(last[1]),
                .grant(grant[1]), .busy(active[1]));
endmodule
