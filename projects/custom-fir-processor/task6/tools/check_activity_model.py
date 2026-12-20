from __future__ import print_function
import os,re,json,hashlib
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
meta_path=os.path.join(root,'results','gate_local.json')
m=json.load(open(meta_path));assert m['completed'] and m['exit_code']==0
folder=os.path.join(root,'quartus','simulation_verilog')
def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        while True:
            b=f.read(4194304)
            if not b:break
            h.update(b)
    return h.hexdigest()
from model_hash import normalized_model_sha256 as normal
models=['fir_power_6_1200mv_85c_slow.vo','fir_power_6_1200mv_85c_v_slow.sdo']
for name in ['imem.mif','dmem.mif','input.mif','reference.hex']:
    assert digest(os.path.join(root,'quartus',name))==m['source_sha256'][name], 'Changed memory/reference: '+name
raw_same=all(digest(os.path.join(folder,n))==m['source_sha256'][n] for n in models)
if raw_same:
    m['normalized_model_sha256']={n:normal(os.path.join(folder,n)) for n in models}
else:
    assert 'normalized_model_sha256' in m, 'Re-simulate this newly fitted model'
    assert all(normal(os.path.join(folder,n))==m['normalized_model_sha256'][n] for n in models), 'Fitted model differs: re-simulate'
wave=digest(os.path.join(folder,'activity.vcd'))
if 'activity_sha256' in m:assert wave==m['activity_sha256'], 'Changed activity file'
m['activity_sha256']=wave
m['model_normalization']='comments, SDF DATE, and order of exact pure wire declarations in one flat module'
with open(meta_path,'w') as f:json.dump(m,f,indent=2)
print('Activity matches its checked fitted model and memory images.')
