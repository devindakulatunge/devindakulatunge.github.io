onerror {quit -code 1 -f}
onbreak {quit -code 1 -f}
run 300 us
vcd file activity.vcd
vcd add /tb_power/dut/*
run 1800 us
vcd flush
puts "POWER_ACTIVITY_PASS start=300us end=2100us clock_period=40ns scope=tb_power/dut flat_fitted_nets"
quit -code 0 -f
