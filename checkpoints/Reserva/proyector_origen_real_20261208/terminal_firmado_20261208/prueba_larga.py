import mpmath as mp
from mpmath import iv
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from modos import all_modes
from larga import tails,I,show,lo,hi,mag
m=all_modes()
mp.mp.dps=90;iv.dps=83
out={}
for n,r in [('decimal',I('.9999999999980490')),('binario',I(float(m[1]['rho'])))]:
 z=tails(r)
 a,d=z[1]
 out[n]={'S_y0_1':show(a),'D_S':show(d),'S_aux_y0_0_p0_1':show(z[3][0]),'D_S_aux':show(z[3][1]),'total_regular':show(z[0][0])}
 assert lo(a)>mp.mpf('17.41984016') and hi(a)<mp.mpf('17.41985259'),out[n]
 assert mag(d)<mp.mpf('2.484e-5'),out[n]
Path(sys.argv[2]).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
