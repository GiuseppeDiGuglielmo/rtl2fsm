// In state B the register p is loaded with a value that depends on its own
// bits. Loaded with all zeros and with all ones it gets the same value, but
// that value is not a constant: p must not be drawn as "p <= 1".
module mixed_load (
    input            clk,
    input            rst,
    input            go,
    input            stop,
    output reg [1:0] p,
    output reg       busy
);
    localparam A = 2'd0, B = 2'd1, C = 2'd2;

    reg [1:0] state;

    always @(posedge clk)
        if (rst)
            state <= A;
        else case (state)
            A: if (go) state <= B;
            B: begin
                if (p[0] ^ p[1]) p <= 2'd2;
                else             p <= 2'd1;
                state <= C;
            end
            C: begin
                p <= 2'd0;
                if (stop) state <= A;
            end
            default: state <= A;
        endcase

    always @(*) busy = state != A;
endmodule
