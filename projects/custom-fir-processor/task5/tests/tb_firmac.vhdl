library ieee;
use ieee.std_logic_1164.all;
use ieee.std_logic_textio.all;
use std.textio.all;

entity tb_firmac is end;
architecture test of tb_firmac is
  signal clk : std_logic := '0';
  signal rstx,glock,t1load,o1load,o2load : std_logic := '0';
  signal t1data,o1data,o2data,r1data : std_logic_vector(31 downto 0);
begin
  clk <= not clk after 5 ns;
  dut: entity work.fu_firmac_always_2
    port map(t1data,t1load,o1data,o1load,o2data,o2load,r1data,glock,rstx,clk);
  process
    file vectors : text open read_mode is "../../tests/rtl_vectors.txt";
    variable row : line;
    variable r,g,t,l1,l2 : integer;
    variable a,b,c,expected : std_logic_vector(31 downto 0);
    variable count : natural := 0;
    function bit_value(n:integer) return std_logic is
    begin if n=0 then return '0';else return '1';end if;end;
  begin
    while not endfile(vectors) loop
      wait until falling_edge(clk);
      readline(vectors,row);
      read(row,r);read(row,g);read(row,t);read(row,l1);read(row,l2);
      hread(row,a);hread(row,b);hread(row,c);hread(row,expected);
      rstx<=bit_value(r);glock<=bit_value(g);t1load<=bit_value(t);
      o1load<=bit_value(l1);o2load<=bit_value(l2);
      t1data<=a;o1data<=b;o2data<=c;
      if r=0 then
        wait for 1 ns;
        assert r1data=x"00000000"
          report "Reset did not clear output before the next clock edge" severity failure;
      end if;
      wait until rising_edge(clk);wait for 1 ns;
      count:=count+1;
      assert r1data=expected
        report "FIRMAC mismatch at vector " & integer'image(count) severity failure;
    end loop;
    report "FIRMAC_RTL_PASS vectors=" & integer'image(count) severity note;
    wait;
  end process;
end;
