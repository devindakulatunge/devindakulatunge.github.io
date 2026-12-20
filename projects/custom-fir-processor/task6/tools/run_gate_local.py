#!/usr/bin/env python
"""Run post-fit ModelSim in guest-local scratch and copy final evidence back.

Python 2.7/3. Sources and fitted netlist are unchanged. Only the simulation
working filesystem differs; the captured signals are all flat fitted nets,
excluding private implementation variables inside vendor simulation models.
"""
from __future__ import print_function
import os,subprocess,shutil,tempfile,time,json,hashlib
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
trial=tempfile.mkdtemp(prefix='assp_power_')
source=os.path.join(root,'quartus','simulation_verilog')
hashes={}
for name in ['fir_power_6_1200mv_85c_slow.vo','fir_power_6_1200mv_85c_v_slow.sdo','reference.hex','imem.mif','dmem.mif','input.mif']:
    parent=source if name.endswith(('.vo','.sdo')) else os.path.join(root,'quartus')
    p=os.path.join(parent,name);shutil.copy2(p,trial)
    with open(p,'rb') as f:hashes[name]=hashlib.sha256(f.read()).hexdigest()
shutil.copy2(os.path.join(root,'tests','tb_power.sv'),trial)
shutil.copy2(os.path.join(root,'tools','activity.do'),trial)
env=os.environ.copy();env['PATH']='/home/user/altera/13.1/modelsim_ase/linuxaloem:'+env['PATH']
started=time.time();rc=0
meta={'working_directory':trial,'source_sha256':hashes,'capture_start_us':300,'capture_end_us':2100,'clock_period_ns':40,'completed':False}
meta_path=os.path.join(root,'results','gate_local.json')
with open(meta_path,'w') as f:json.dump(meta,f,indent=2)
commands=[['vlib','work'],['vlog','-work','work','fir_power_6_1200mv_85c_slow.vo','tb_power.sv']]
with open(os.path.join(root,'results','gate_local_compile.log'),'w') as log:
    for cmd in commands:
        rc=subprocess.call(cmd,cwd=trial,env=env,stdout=log,stderr=subprocess.STDOUT)
        if rc:raise SystemExit(rc)
command=['vsim','-c','-t','ps','+typdelays','-L','altera_ver','-L','cycloneiii_ver','-L','lpm_ver','-L','altera_mf_ver','work.tb_power','-do','activity.do']
with open(os.path.join(root,'results','gate_local_simulation.log'),'w') as log:
    rc=subprocess.call(command,cwd=trial,env=env,stdout=log,stderr=subprocess.STDOUT)
with open(os.path.join(root,'results','gate_local_simulation.log')) as f:text=f.read()
passed=rc==0 and 'FIR_GATE_PASS checked_bytes=' in text and 'POWER_ACTIVITY_PASS' in text
if passed:shutil.copy2(os.path.join(trial,'activity.vcd'),source)
meta.update(exit_code=rc,completed=passed,seconds=time.time()-started)
with open(meta_path,'w') as f:json.dump(meta,f,indent=2)
print(json.dumps(meta,indent=2))
raise SystemExit(0 if passed else 1)
