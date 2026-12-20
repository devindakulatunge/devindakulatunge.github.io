-- FIR multiply-accumulate unit, Devinda Kulatunge, 2026.
-- Contract: low 32 bits of signed(a)*signed(b)+signed(c).
-- Two enabled clock edges, II=1 for independent operations.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity fu_firmac_always_2 is
  generic (dataw : integer := 32; busw : integer := 32);
  port (
    t1data : in std_logic_vector(dataw-1 downto 0);
    t1load : in std_logic;
    o1data : in std_logic_vector(dataw-1 downto 0);
    o1load : in std_logic;
    o2data : in std_logic_vector(dataw-1 downto 0);
    o2load : in std_logic;
    r1data : out std_logic_vector(busw-1 downto 0);
    glock, rstx, clk : in std_logic
  );
end fu_firmac_always_2;

architecture rtl of fu_firmac_always_2 is
  signal operand_b, operand_c : signed(dataw-1 downto 0);
  signal product_stage, addend_stage, result_reg : signed(dataw-1 downto 0);
  signal valid_stage : std_logic;
begin
  assert dataw=32 and busw=32
    report "FIRMAC implementation requires 32-bit ports" severity failure;
  r1data <= std_logic_vector(result_reg);
  process(clk,rstx)
    variable b, c : signed(dataw-1 downto 0);
    variable product : signed(2*dataw-1 downto 0);
  begin
    if rstx='0' then
      operand_b <= (others=>'0');
      operand_c <= (others=>'0');
      product_stage <= (others=>'0');
      addend_stage <= (others=>'0');
      result_reg <= (others=>'0');
      valid_stage <= '0';
    elsif rising_edge(clk) then
      if glock='0' then
        if valid_stage='1' then
          result_reg <= product_stage + addend_stage;
        end if;
        valid_stage <= t1load;
        if o1load='1' then operand_b <= signed(o1data); end if;
        if o2load='1' then operand_c <= signed(o2data); end if;
        if t1load='1' then
          b := operand_b;
          c := operand_c;
          if o1load='1' then b := signed(o1data); end if;
          if o2load='1' then c := signed(o2data); end if;
          product := signed(t1data)*b;
          -- Slice explicitly: signed resize is not modulo truncation.
          product_stage <= product(dataw-1 downto 0);
          addend_stage <= c;
        end if;
      end if;
    end if;
  end process;
end rtl;
