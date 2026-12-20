#!/usr/bin/env bash
set -eu
assp_root=$(cd -- "$(dirname -- "$0")/.." && pwd)
cd "$assp_root/quartus"
if [ ! -s simulation_verilog/activity.vcd ]; then
  if [ -f simulation_verilog/activity.vcd.xz ]; then
    xz -dc simulation_verilog/activity.vcd.xz > simulation_verilog/activity.vcd
  elif [ -f simulation_verilog/activity.vcd.gz ]; then
    gzip -dc simulation_verilog/activity.vcd.gz > simulation_verilog/activity.vcd
  fi
fi
test -s simulation_verilog/activity.vcd
python ../tools/check_activity_model.py
quartus_sh -t ../tools/configure_power.tcl > ../results/power_configuration.log 2>&1
quartus_pow fir_power --estimate_power=on --voltage=1200 \
  --vcd_filter_glitches=on > ../results/power.log 2>&1
echo 'PowerPlay finished; check activity coverage, temperatures and confidence.'
