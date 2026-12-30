// The register starts in BOOT and never returns to it. Yosys finds the
// states in the values that a register is assigned, so it would extract a
// machine without BOOT: the script does not take this register on its own.
module lost_init (
    input  clk,
    input  a,
    input  b,
    output y
);
    localparam BOOT = 2'd0, RUN = 2'd1, WAIT = 2'd2, DONE = 2'd3;

    reg [1:0] state = BOOT;

    always @(posedge clk)
        case (state)
            BOOT: if (a) state <= RUN;
            RUN:  if (b) state <= WAIT;
            WAIT: if (a) state <= DONE;
            DONE: state <= RUN;
        endcase

    assign y = state == BOOT;
endmodule
