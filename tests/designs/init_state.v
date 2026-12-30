// The style of many FPGA designs: the state register has an initial value,
// and the next values are worked out in one block as "*_next" signals.
// Yosys does not take such a register as a state register on its own; the
// script takes it. "seen" is cleared by an input in every state: an output
// with a condition of its own.
module init_state (
    input        clk,
    input        rst,
    input        valid,
    input        last,
    input        clear,
    output       ready,
    output reg   seen
);
    localparam [1:0] STATE_IDLE = 2'd0, STATE_BODY = 2'd1,
                     STATE_DONE = 2'd2;

    reg [1:0] state_reg = STATE_IDLE, state_next;
    reg       ready_reg = 1'b0, ready_next;

    assign ready = ready_reg;

    always @* begin
        state_next = STATE_IDLE;
        ready_next = 1'b0;
        case (state_reg)
            STATE_IDLE: begin
                ready_next = 1'b1;
                if (valid) state_next = last ? STATE_DONE : STATE_BODY;
            end
            STATE_BODY: begin
                ready_next = 1'b1;
                state_next = (valid && last) ? STATE_DONE : STATE_BODY;
            end
            STATE_DONE: state_next = STATE_IDLE;
            default: state_next = STATE_IDLE;
        endcase
    end

    always @(posedge clk) begin
        state_reg <= state_next;
        ready_reg <= ready_next;
        if (state_reg == STATE_DONE) seen <= 1'b1;
        if (clear) seen <= 1'b0;
        if (rst) begin
            state_reg <= STATE_IDLE;
            ready_reg <= 1'b0;
            seen <= 1'b0;
        end
    end
endmodule
