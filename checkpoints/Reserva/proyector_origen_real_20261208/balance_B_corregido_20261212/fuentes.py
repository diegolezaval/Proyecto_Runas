"""Mayorantes de datos iniciales, prefijos y observadores en coordenada radial x q / sqrt(64000)."""
from pathlib import Path
import numpy as np
import sys,json,math
import mpmath as mp
from mpmath import iv
L=np.longdouble
def cap(v):
    return math.nextafter(float(L(v)*L('1.000000002')+L('1e-49')),math.inf)
def mag(y):return np.hypot(y[0],y[1]) if len(y)==2 else np.abs(y[0])
def transform(n,region):
    # Bounds for all p in [0,0.5], [0.5,2.5], [2.5,pi-1.e-4].
    j=np.arange(n,dtype=L); j[0]=1
    if region<2: b=(L('1.086') if region==0 else L('2.005'))/j
    else:
        N=L('10002')
        b=1/j+L(2)/3*np.where(j<=N,1+np.log(N/j),N/j)
    vals=np.exp(b)*L('1.00000001')
    vals[0]=[6,28,9200][region]
    return vals
def get(repo,raw):
    base=repo/'checkpoints/Reserva/proyector_origen_real_20261208'
    sys.path[:0]=list(map(str,[base/'banda_abierta_20261211',base/'batido_2_3_20261211',base.parent/'proyector_espacial_20261207',base.parent/'calibracion_ciega_lector_20261207']))
    import acotar as ac, modos
    from banda import faces
    spec=ac.read(base/'tercer_modo_fisico_20261210/RESULTADO.json')
    ef=faces(repo,spec)
    assert all(ac.hi(abs(z))<.01 for z in ef)
    arr,rawr=ac.inputs(raw)
    modes=modos.all_modes()
    N=1500000
    assert rawr.shape[1]+12<63000
    mp.mp.dps=95;iv.dps=80
    diag,ell,w,rt,alt,pars=ac.geometry(N,modes)
    mvec=np.asarray([m['vec'][159:161] for m in modes],dtype=L)
    assert np.all(np.abs(mvec[:,0])<L('1.001')) and np.all(mvec[:,1]==1)
    x=np.arange(N,dtype=L)+L('.5')
    mu=1+1/(12*x*x)
    # Coefficients of the two projections acting on r=x*q/sqrt(64000).
    short=w[2]*alt*np.sqrt(mu)
    long=w[4]*alt*np.sqrt(mu)
    # For n>=2480, combine the two geometric tails before taking moduli.
    r,cl,cr=pars[1]
    Il=iv.mpf
    longtail=iv.sqrt(Il(64000))*abs(cr*r-cl*r**4721)/(1-r)
    assert ac.hi(longtail)<mp.mpf('1e-10')
    r,cl,cr=pars[0]
    shorttail=iv.sqrt(Il(64000))*(abs(cr)*abs(r)**(N-2479)+abs(cl)*abs(r)**(N+2241))/(1-abs(r))
    assert ac.hi(shorttail)<mp.mpf('2e-10')
    # The long-tail bound starts at 2480, the short-tail bound at N.
    result={'observadores':[],'datos':{},'caras_modo_3':list(map(ac.report,ef))}
    G=rawr.shape[1]+12
    weights=[]
    for k in range(3):
        f=transform(N,k)
        weights.append(f[:G].copy())
        q=abs(short)
        all_short=(q@f)+L('1e-8')
        all_long=abs(long[:2480])@f[:2480]+L('1e-9')*f[2480]+L('2e-20')*np.sum(f[:2480])
        # Group terms in adjacent pairs, leaving j=0,1 unpaired.
        a=short[2::2];b=short[3::2];z=x[2::2]-L('.5');F=f[2::2]
        c0=q[:2]@f[:2]+abs(a+b)@F+abs(b)@(F/(2*z*z))+L('1e-8')
        c1=abs(b)@F+L('1e-8')
        c2=abs(b)@(F/(6*z))+L('1e-8')
        result['observadores'].append(dict(cara=cap(f[2399]),corto=cap(all_short),largo=cap(all_long),pares=list(map(cap,[c0,c1,c2]))))
    ratio=L(4799)/4801
    # Filter and *all* the polynomial coefficients for the two projected faces.
    for ni,(name,q,p,_) in enumerate(arr):
        assert len(q)-1 in (600000,984000)
        # The projection of the splice was already updated in ac.inputs.
        Q=q[:-1].astype(L); P=p[:-1].reshape(len(q)-1,2,3).astype(L)
        Y=Q-P[:,0:1,:]*mvec[0,None,:,None]-P[:,1:2,:]*mvec[1,None,:,None]
        for f,inds in [('Phi',[0,1]),('chi',[2])]:
            res={}
            result['datos'][name+'/'+f]=res
            H=Y[:,:,inds].transpose(2,1,0)
            env=np.sum(np.abs(Q[:,:,inds]))+2*L('1.01')*np.sum(np.abs(P[:,:,inds]))
            hist=[]
            for data in (H[:,0],H[:,1],H[:,1]-ratio*H[:,0]):
                rows=[]
                for n in range(5):
                    vol=mag(data);err=L('1e-16')*(2**n)*env
                    rows.append([cap(vol.sum()+err),cap(vol[0]+vol[-1]+err)])
                    data=np.diff(data,axis=1)
                hist.append(rows)
            res['prefijo']=hist
            proj=spec['pulsos'][name]['proyecciones_firmadas_q_v']
            res['modo']=[cap(sum(max(abs(L(y)) for y in proj[i+t]) for i in inds)) for t in (0,3)]
            for key,ij in [('q',0),('v',3)]:
                idx=np.array(inds)+6*ni+ij
                b=np.zeros((len(idx),G),dtype=L)
                b[:,:G-12]=rawr[idx]*rt[None,:G-12]
                err=L('2e-17')*abs(b).sum()
                data=[]
                for d in range(11):
                    u=mag(b)
                    # Multiply symmetric-coordinate input by sqrt(mu) to get the RHS.
                    norms=[cap((u*np.sqrt(mu[:G]))@F+2*F[0]*err) for F in weights]
                    # Analytic terms at projected faces. Bound the contractions directly.
                    proj0=abs(w[2,:G])@u
                    proj1=(abs(w[4,:G])+L('2e-20'))@u
                    z=[cap(u[l]/rt[l]+L('1.001')*(proj0+proj1)+err) for l in (2399,2400)]
                    data.append(dict(S=norms,obs=z))
                    if d==10:break
                    err=L('1.1')*(err+L('3e-17')*abs(b).sum())
                    a=b*(diag[:G]/6400)
                    a[:,1:]-=b[:,:-1]*(ell[1:G]/6400)
                    a[:,:-1]-=b[:,1:]*(ell[1:G]/6400)
                    b=a
                res[key]=data
        del Q,P,Y,H
    return result
if __name__=='__main__':
    repo,raw,out=[Path(t).resolve() for t in sys.argv[1:]]
    assert __debug__ and np.finfo(L).nmant>=63
    v=get(repo,raw)
    (out/'FUENTES_LEJANAS.json').write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
