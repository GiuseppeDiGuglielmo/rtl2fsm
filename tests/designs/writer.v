// Outputs with conditions of their own: "ack" depends on "full" and "valid"
// in the state WAIT, and "error" is set and cleared by inputs that do not
// change the state. "mode" is a copy of an input.
module writer (
    input  wire clk,
    input  wire rst,
    input  wire start,
    input  wire valid,
    input  wire full,
    input  wire clear,
    input  wire dir,
    output wire ack,
    output reg  error,
    output reg  mode
);
    localparam IDLE = 2'd0, WAIT = 2'd1, DONE = 2'd2;
    reg [1:0] state;

    assign ack = state == WAIT && valid && !full;

    always @(posedge clk)
        if (rst) begin
            state <= IDLE;
            error <= 1'b0;
            mode <= 1'b0;
        end else begin
            case (state)
                IDLE: if (start) begin
                    state <= WAIT;
                    mode <= dir;
                end
                WAIT: if (!start) state <= DONE;
                default: state <= IDLE;
            endcase
            if (clear) error <= 1'b0;
            else if (state == WAIT && valid && full) error <= 1'b1;
        end
endmodule
