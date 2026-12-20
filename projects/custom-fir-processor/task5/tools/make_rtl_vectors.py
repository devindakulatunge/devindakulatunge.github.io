#!/usr/bin/env python3
"""Independent full-width modular oracle plus operand/timing scenarios."""
from pathlib import Path
import random,json
root=Path(__file__).resolve().parents[1]
rng=random.Random(20261128); stimuli=[]
def tick(r=1,g=0,t=0,l1=0,l2=0,a=0,b=0,c=0):
    stimuli.append((r,g,t,l1,l2,a&0xffffffff,b&0xffffffff,c&0xffffffff))
tick(r=0)
corners=[0,1,0xffffffff,0x7fffffff,0x80000000,0xffff8000,32767,128,7601]
for a in corners:
    for b in corners:
        for c in [0,1,0x80000000,0xffffffff]:
            tick(t=1,l1=1,l2=1,a=a,b=b,c=c)
tick();tick()
# Separate operand loads, re-use, bubbles and ignored loads during a stall.
tick(l1=1,b=19);tick(l2=1,c=23);tick(t=1,a=17)
tick(g=1,t=1,l1=1,l2=1,a=91,b=92,c=93)
tick(g=1);tick();tick();tick(t=1,a=3);tick()
# Reset invalidates an operation already in the pipeline, even under glock.
tick(t=1,l1=1,l2=1,a=200,b=300,c=400)
tick(r=0,g=1);tick();tick()
for _ in range(4096):
    tick(r=int(rng.randrange(97)!=0),g=int(rng.randrange(5)==0),
         t=rng.randrange(2),l1=rng.randrange(2),l2=rng.randrange(2),
         a=rng.getrandbits(32),b=rng.getrandbits(32),c=rng.getrandbits(32))
tick();tick()
# The scoreboard queues a completed mathematical operation, not RTL stages.
bheld=cheld=result=0; pending=None; lines=[];triggers=stalls=resets=0
for r,g,t,l1,l2,a,b,c in stimuli:
    if not r:
        bheld=cheld=result=0;pending=None;resets+=1
    elif not g:
        if pending is not None:result=pending
        if l1:bheld=b
        if l2:cheld=c
        pending=((a*bheld+cheld)&0xffffffff) if t else None
        triggers+=t
    else:stalls+=1
    lines.append('%d %d %d %d %d %08X %08X %08X %08X' % (r,g,t,l1,l2,a,b,c,result))
(root/'tests/rtl_vectors.txt').write_text('\n'.join(lines)+'\n')
(root/'results/rtl_vectors.json').write_text(json.dumps(dict(seed=20261128,cycles=len(lines),enabled_triggers=triggers,locked_cycles=stalls,reset_cycles=resets),indent=2)+'\n')
print(len(lines),'cycle vectors')
