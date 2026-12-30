// A command dispatcher. Its conditions are comparisons of two words with
// several constants: "cmd == 1" and "cmd == 2" cannot both be true, and
// neither can "level == 0" and "level == 7".
module dispatch (
    input            clk,
    input            rst,
    input      [1:0] cmd,
    input      [2:0] level,
    input            go,
    output reg       busy,
    output reg       alarm
);
    localparam IDLE = 3'd0, LOAD = 3'd1, RUN = 3'd2, WAIT = 3'd3,
               STOP = 3'd4;

    reg [2:0] state, next;

    always @(*) begin
        next  = state;
        busy  = 1'b1;
        alarm = 1'b0;
        case (state)
            IDLE: begin
                busy = 1'b0;
                case (cmd)
                    2'd1: next = LOAD;
                    2'd2: next = RUN;
                    2'd3: if (go) next = STOP;
                    default: ;
                endcase
            end
            LOAD: next = RUN;
            RUN: begin
                if (level == 3'd0)
                    next = IDLE;
                else if (level < 3'd3)
                    next = RUN;
                else if (level == 3'd7) begin
                    next  = STOP;
                    alarm = 1'b1;
                end else
                    next = WAIT;
            end
            WAIT: if (go) next = (level >= 3'd3) ? RUN : IDLE;
            STOP: if (cmd == 2'd0) next = IDLE;
            default: next = IDLE;
        endcase
    end

    always @(posedge clk)
        if (rst) state <= IDLE;
        else     state <= next;
endmodule
