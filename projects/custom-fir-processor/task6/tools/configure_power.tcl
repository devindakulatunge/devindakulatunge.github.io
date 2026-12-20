load_package project
project_open fir_power
# Apply activity to the fitted top-level entity. The VCD scope remains tb_power/dut.
set_power_file_assignment -vcd_file simulation_verilog/activity.vcd \
    -section_id measured_activity -to fir_system \
    -vcd_start_time {300 us} -vcd_end_time {2100 us}
set_global_assignment -name POWER_VCD_FILTER_GLITCHES ON
set_global_assignment -name POWER_USE_DEVICE_CHARACTERISTICS TYPICAL
set_global_assignment -name POWER_AUTO_COMPUTE_TJ OFF
set_global_assignment -name POWER_TJ_VALUE 85
set_global_assignment -name POWER_REPORT_SIGNAL_ACTIVITY ON
set_global_assignment -name POWER_REPORT_POWER_DISSIPATION ON
export_assignments
project_close
