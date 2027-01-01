library ieee;
use ieee.std_logic_1164.all;

entity pulse is
  port (clk, reset, start : in std_logic; done : out std_logic);
end entity;

architecture rtl of pulse is
  type phase is (idle, busy, finish);
  signal state : phase;
begin
  process (clk, reset)
  begin
    if reset = '1' then
      state <= idle;
    elsif rising_edge(clk) then
      if state = idle then
        if start = '1' then
          state <= busy;
        end if;
      elsif state = busy then
        state <= finish;
      else
        state <= idle;
      end if;
    end if;
  end process;
  done <= '1' when state = finish else '0';
end architecture;
