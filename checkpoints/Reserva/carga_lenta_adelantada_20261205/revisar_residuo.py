"""Read-only held-out diagnostic, not a directional or tail certificate."""
import ast, hashlib, json, sys
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.fft import fft,ifft,fftfreq,next_fast_len
folder=Path(sys.argv[1]); raw=folder/'datos'
meta=json.loads((raw/'ADQUISICION.json').read_text())
controls=json.loads((raw/'CONTROLES.json').read_text())
for label,key in [('pos0','final'),('solo_lenta',''),('solo_portadora',''),('extension','')]:
    with (raw/(label+'.npy')).open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==(meta[key]['huella'] if key else controls['huellas'][label]['sha'])
src=ast.parse((folder/'direccion.py').read_text())
definitions=[d for d in src.body if isinstance(d,ast.FunctionDef) and d.name in ('basis','flux','add')]
exec(compile(ast.Module(body=definitions,type_ignores=[]),'direccion.py','exec'))
h=meta['h'];dt=meta['dt']; r=np.array(meta['radios']);off=np.array(meta['offsets']);face=60.
idx=[int(np.where(off==j)[0][0]) for j in [-1,0]]
mass=list(np.sqrt(meta['theta'][:2]))
peak={}
def read(t0,t1):
    i,j=round(t0/dt),round(t1/dt)
    cmb=np.load(raw/'pos0.npy',mmap_mode='r')[i+1:min(j,300000)+1]
    if j>300000:
        cmb=np.concatenate([cmb,np.load(raw/'extension.npy',mmap_mode='r')[max(0,i-300000):j-300000]])
    S=np.load(raw/'solo_lenta.npy',mmap_mode='r')[i:j]
    C=np.load(raw/'solo_portadora.npy',mmap_mode='r')[i:j]
    return cmb,S+C
def fields(y):
    return [y[:,:,0]+1j*y[:,:,1],y[:,:,3]+1j*y[:,:,4],y[:,:,2],y[:,:,5]]
def totals(f,s,t):
    q=np.c_[f[s],f[s,0]*t[s]]
    return {'firmado':np.trapezoid(q,dx=dt,axis=0).tolist(),'L1':np.trapezoid(abs(q),dx=dt,axis=0).tolist()}
def analyze(t0,t1,edge):
    global freq,N
    cmb,iso=map(fields,read(t0,t1)); delta=[a-b for a,b in zip(cmb,iso)]
    n=len(delta[0]); t=t0+dt*(np.arange(n)+1); N=next_fast_len(n*2); freq=2*np.pi*fftfreq(N,dt)
    basis.cache_clear()
    win=np.sin(.5*np.pi*np.clip(np.minimum(t-t0,t1-t)/edge,0,1))**2
    Y=[fft((v*r)*win[:,None],n=N,axis=0,workers=1) for v in delta]
    Z=[fft((v*r)*win[:,None],n=N,axis=0,workers=1) for v in iso]
    base=[p[:,idx] for p in iso]; combined=[p[:,idx] for p in cmb]
    F=flux(combined)-flux(base); segment=(t>=125)&(t<=240)
    results={}
    for name,train in [('pares',np.arange(0,len(r),2)),('impares',np.arange(1,len(r),2)),('todas',np.arange(len(r)))]:
        test=np.setdiff1d(np.arange(len(r)),train)
        if not len(test):test=train
        cuts={}
        for cut in [.0001,.002,.012]:
            dplus=[];dminus=[];bplus=[];stats=[]
            for j,(y,z) in enumerate(zip(Y,Z)):
                typ=j//2; k,U=basis(typ,cut,[18.,140.][typ],True)
                c=U[:,train]; A=np.sum(abs(c)**2,axis=1); H=np.sum(c*c,axis=1); det=A*A-abs(H)**2
                def solve(V):
                    x=V[k][:,train]
                    P=(x*c.conj()).sum(axis=1); M=(x*c).sum(axis=1)
                    return (A*P-H.conj()*M)/det,(A*M-H*P)/det
                a,b=solve(y); w=solve(z)[0]
                def signal(a,U):
                    S=np.zeros((N,2),complex); S[k]=a[:,None]*U[:,idx]/r[idx]; v=ifft(S,axis=0,workers=1)[:n]
                    return v.real if typ else v
                dplus.append(signal(a,U));dminus.append(signal(b,U.conj()));bplus.append(signal(w,U))
                e=y[k][:,test]-a[:,None]*U[:,test]-b[:,None]*U[:,test].conj()
                norm=lambda a:float(np.sum(abs(a)**2))
                S=norm(y[:,test]); L=norm(y[k][:,test])
                mask1=abs(abs(freq)-1.0311)<.15;mask2=abs(abs(freq)-5.315)<.27
                stats.append({'fuera_filtro_fraccion':max(0,1-L/S),'error_rel_rms_dentro':(norm(e)/L)**.5,
                  'potencia_rel_alrededor_1p031':norm(y[mask1][:,test])/S,'potencia_rel_alrededor_5p315':norm(y[mask2][:,test])/S})
            DP=flux(add(bplus,dplus))-flux(bplus)
            DR=flux(add(base,add(dplus,dminus)))-flux(base)
            cuts[str(cut)]={'prediccion_sondas':stats,'cambio_entrada_proyectado_con_cruce':totals(DP,segment,t),
              'discrepancia_no_reconstruida':totals(F-DR,segment,t)}
        results[name]=cuts
    return {'interaccion_exacta':totals(F,segment,t),'ajustes':results}
report={f'{a}_{b}_{c}':analyze(a,b,c) for a,b,c in [(65,300,40),(85,345,32),(95,285,28)]}
Path(sys.argv[2]).write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')
