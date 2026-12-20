#!/usr/bin/env python
"""Adapt native HDB one-bit vector ports to its bundled scalar FIFO entities.

This is a representation-only repair: logic still uses exactly bit zero.
Run after ProGe; original vendor text and hashes are retained for audit.
Python 2.7/3 compatible.
"""
from __future__ import print_function
import os,re,hashlib,json
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
saved=os.path.join(root,'environment','vendor_fifo')
if not os.path.isdir(saved):os.makedirs(saved)
record_path=os.path.join(saved,'HASHES.json')
record=json.load(open(record_path)) if os.path.exists(record_path) else {}
for filename,external in [('fifo_stream_in_1.vhd','ext_rdack'),('fifo_stream_out_1.vhdl','ext_dv')]:
    p=os.path.join(root,'hardware','vhdl',filename)
    raw=open(p,'rb').read();text=raw.decode('utf-8')
    if 't1opcode(0)' in text:
        print('FIFO representation already adapted:',filename);continue
    with open(os.path.join(saved,filename),'wb') as f:f.write(raw)
    before,after=text.split('architecture rtl',1)
    for name in ['t1opcode',external]:
        before,n=re.subn(r'(\b'+name+r'\s*:\s*(?:in|out)\s+)std_logic(\s*(?:;|--))',r'\1std_logic_vector(0 downto 0)\2',before,flags=re.I)
        assert n==1,(filename,name,n)
        after=re.sub(r'\b'+name+r'\b',name+'(0)',after)
    patched=(before+'architecture rtl'+after).encode('utf-8')
    with open(p,'wb') as f:f.write(patched)
    record[filename]={'original_sha256':hashlib.sha256(raw).hexdigest(),'adapted_sha256':hashlib.sha256(patched).hexdigest()}
with open(record_path,'w') as f:json.dump(record,f,indent=2)
print('Adapted FIFO opcode and external strobe ports to one-bit vectors.')
