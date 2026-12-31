// Fourteen states in a ring. In a row, the edge from the last state back to
// the first one is longer than TeX can draw from box to box.
module ring (
    input  wire clk,
    input  wire rst,
    input  wire go,
    input  wire skip,
    output wire last
);
    localparam S0 = 4'd0, S1 = 4'd1, S2 = 4'd2, S3 = 4'd3, S4 = 4'd4,
               S5 = 4'd5, S6 = 4'd6, S7 = 4'd7, S8 = 4'd8, S9 = 4'd9,
               S10 = 4'd10, S11 = 4'd11, S12 = 4'd12, S13 = 4'd13;
    reg [3:0] state;

    assign last = state == S13;

    always @(posedge clk)
        if (rst)
            state <= S0;
        else
            case (state)
                S0: if (go) state <= S1;
                S1: if (go) state <= S2;
                S2: if (skip) state <= S0; else if (go) state <= S3;
                S3: if (go) state <= S4;
                S4: if (go) state <= S5;
                S5: if (go) state <= S6;
                S6: if (go) state <= S7;
                S7: if (go) state <= S8;
                S8: if (go) state <= S9;
                S9: if (go) state <= S10;
                S10: if (go) state <= S11;
                S11: if (go) state <= S12;
                S12: if (go) state <= S13;
                S13: if (go) state <= S0;
                default: state <= S0;
            endcase
endmodule
