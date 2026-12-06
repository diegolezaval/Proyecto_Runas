"""Preserves the original computation; only adds an atomic restart around native blocks."""
from pathlib import Path
import json,os,sys,time
import numpy as np
from barrer import h,dt,g,n,l,m,D,C,scale,ensayo,medir,diseno,fp,diagnostic,compile_lib
out=Path(sys.argv[1]); limit=int(sys.argv[2]) if len(sys.argv)>2 else 240
receipt=out/'RESULTADO.json'; report=json.loads(receipt.read_text())
if 'adelantada' in report: raise SystemExit('Adelantada ya consta como completa')
assert fp(out/'original.npy')==report['original']['sha']
t0=-384; name='adelantada'
cp=out/'retoma.npz'
tracefile=out/(name+'_recuperada.npy')
stats=np.zeros((240-t0,12))
def add(u,b):
    for k,start in enumerate([0,2320,2400,2480]):
        u[k,:,l+start:l+n]+=b[:,start+1:-1]*scale[start:]
def snap(q,v,p,w):
    y=np.r_[q[:,2400:2402].ravel(),v[:,2400:2402].ravel()]
    a=np.concatenate((p[:,:,l+2399:l+2401]*(1./scale[2399:2401]),w[:,:,l+2399:l+2401]*(1./scale[2399:2401])),axis=1).reshape(4,12)
    return np.vstack([y,a])
if cp.exists():
    f0=np.load(cp);start=int(f0['start']);q,v,p,w,stats=[np.ascontiguousarray(f0[k]) for k in ('q','v','p','w','stats')]
    stock=json.loads(str(f0['stock'])); trace=np.load(tracefile,mmap_mode='r+')
    assert np.array_equal(trace[(start-t0)*1000],snap(q,v,p,w))
else:
    start=t0;stock={}
    q,v=map(medir.pad,diseno.sample(g.r,t0)*medir.smooth((g.r-60)/5)*medir.smooth((540-g.r)/20))
    p=np.zeros((4,3,m));w=np.zeros_like(p);add(p,q);add(w,v)
    trace=np.lib.format.open_memmap(tracefile,mode='w+',dtype='<f8',shape=((240-t0)*1000+1,5,12))
    trace[0]=snap(q,v,p,w)
tic=time.monotonic(); f=compile_lib()
for s in range(start,limit):
    k=s-t0
    if s==0:
        z=np.array([-.00012151656454642134,9.68321755476696e-05,.002557765422762784])
        x,y=medir.carrier(ensayo,g,z);q+=x;v+=y;add(p,x);add(w,y)
        assert np.array_equal(trace[k*1000],snap(q,v,p,w))
    if s in (0,105,125,156):
        stock[str(s)]=g.measure(q,v,np.ones(n))[:6]
    stats[k].fill(0)
    assert f(n,m,l,1000,dt,g.lo,g.hi,g.theta,D,C,scale,q,v,p,w,trace[k*1000+1:(k+1)*1000+1],stats[k])==0
    j=s+1
    if j%10==0 or j==limit:
        trace.flush()
        with (out/'retoma.tmp').open('wb') as dst:
            np.savez(dst,start=j,q=q,v=v,p=p,w=w,stats=stats,stock=json.dumps(stock))
            dst.flush();os.fsync(dst.fileno())
        os.replace(out/'retoma.tmp',cp)
        print('retoma verificada',j,round(time.monotonic()-tic,1),flush=True)
if limit==240:
    stock['240']=g.measure(q,v,np.ones(n))[:6]
    np.savetxt(out/(name+'_fuentes.csv'),np.c_[np.arange(t0+1,241),stats],delimiter=',',fmt='%.16g',
        header='tau,NL_abs_Re,NL_abs_Im,NL_abs_chi,banda_Re,banda_Im,banda_chi,ext_Re,ext_Im,ext_chi,def_Re,def_Im,def_chi')
    t=t0+dt*np.arange(len(trace))
    post=out/'adelantada.npy'; old=out/'adelantada_interrumpida.npy'
    if post.exists() and not old.exists():os.replace(post,old)
    os.replace(tracefile,post)
    report[name]=dict(t0=t0,ventanas=diagnostic(t,trace),estados=stock,sha=fp(post))
    tmp=out/'RESULTADO.tmp';tmp.write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')
    os.replace(tmp,receipt)
    print('adelantada completa',round(time.monotonic()-tic,2))
