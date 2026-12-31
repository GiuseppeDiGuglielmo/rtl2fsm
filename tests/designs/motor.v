// "stop" sends every state to IDLE, and "fault" every state to FAIL: the
// picture has one arrow for each of them.
module motor (
    input  wire       clk,
    input  wire       rst,
    input  wire       stop,
    input  wire       fault,
    input  wire       go,
    input  wire       ready,
    input  wire       ack,
    output reg        drive,
    output reg        alarm,
    output reg        brake
);
    localparam IDLE = 3'd0, SPIN = 3'd1, RUN = 3'd2, SLOW = 3'd3, FAIL = 3'd4;
    reg [2:0] state;

    always @(posedge clk)
        if (rst)
            state <= IDLE;
        else if (fault)
            state <= FAIL;
        else if (stop)
            state <= IDLE;
        else
            case (state)
                IDLE: if (go) state <= SPIN;
                SPIN: if (ready) state <= RUN;
                RUN: if (!go) state <= SLOW;
                SLOW: if (go) state <= RUN;
                      else if (ready) state <= IDLE;
                FAIL: if (ack) state <= IDLE;
                default: state <= IDLE;
            endcase

    always @(*) begin
        drive = state == SPIN || state == RUN;
        alarm = state == FAIL;
        brake = state == SLOW;
    end
endmodule
