// A state register of one bit with an asynchronous reset. Yosys does not
// take it as a state register on its own: it is drawn with --state run.
module run_flag (
    input  clk,
    input  rst_n,
    input  go,
    input  stop,
    output busy
);
    reg run;

    always @(posedge clk or negedge rst_n)
        if (!rst_n)           run <= 1'b0;
        else if (!run && go)  run <= 1'b1;
        else if (run && stop) run <= 1'b0;

    assign busy = run;
endmodule
