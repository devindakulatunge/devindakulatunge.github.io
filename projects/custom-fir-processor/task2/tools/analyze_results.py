#!/usr/bin/env python3
from pathlib import Path
import json,re,xml.etree.ElementTree as ET,copy
root=Path(__file__).resolve().parents[1]
gold=list(map(int,(root/'data/reference.out').read_text().split()))
def connections(name):
    a=ET.parse(root/'target'/name).getroot()
    return {(s.attrib['name'],r.tag,r.findtext('bus'),r.findtext('segment')) for s in a.findall('socket') for r in s}
before=connections('fir_custom.adf');after=connections('fir_optimized.adf')
assert after<before
def non_connection_structure(name):
    a=ET.parse(root/'target'/name).getroot()
    for s in a.findall('socket'):
        for n in list(s):
            if n.tag in ['reads-from','writes-to']:s.remove(n)
    def canonical(n):
        return (n.tag,tuple(sorted(n.attrib.items())),(n.text or '').strip(),tuple(sorted(canonical(c) for c in n)))
    return canonical(a)
assert non_connection_structure('fir_custom.adf')==non_connection_structure('fir_optimized.adf')
out={}
for name in ['starting','reduced']:
    d=root/'results'/name
    values=list(map(int,(d/'stream_out.out').read_text().split()))
    log=(d/'simulation.log').read_text()
    r={k:int(v,0) for k,v in re.findall(r'^(FILTER_CYCLES|INPUT_COUNT|OUTPUT_COUNT|CHECKSUM|TOTAL_CYCLES)=(\w+)',log,re.M)}
    assert values==gold and len(values)==r['INPUT_COUNT']==r['OUTPUT_COUNT']==16384
    assert all(0<=v<=255 for v in values)
    assert bytes(values)==bytes(gold)
    assert r['CHECKSUM']==sum(gold)==2092657
    assert re.search(r'^FIRMAC\s+100% of FU total \(261440 executions\)',log,re.M)
    r['all_bytes_equal']=True;out[name]=r
out.update(selected_configuration=12,starting_connections=len(before),reduced_connections=len(after),removed_connections=sorted(before-after),non_connection_structure_equal=True,decoded_byte_comparison=True,connection_reduction_percent=100*(len(before)-len(after))/len(before),whole_program_cycle_worsening_percent=100*(out['reduced']['TOTAL_CYCLES']/out['starting']['TOTAL_CYCLES']-1),cycle_worsening_limit_percent=2)
assert out['starting']['TOTAL_CYCLES']==4382645
assert out['reduced']['TOTAL_CYCLES']<=1.02*out['starting']['TOTAL_CYCLES']
(root/'results/analysis.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
