"""Residuo del lector con resolvente físico abierto y prefijo causal."""
import ctypes as ct
from pathlib import Path
import sys,hashlib,json,subprocess
import numpy as np
import mpmath as mp
from mpmath import iv
from modos import all_modes
from par import weights

mp.mp.dps=100;iv.dps=90
DIR=Path(__file__).resolve().parent
P=2400
T=mp.mpf('0.001')
NAMES=['original','adelantada']
BR=[('inferior','.9999999999980490314196219063884','.9999999999980490314196219063886'),
    ('superior','-.9999856157203378397624676894358','-.9999856157203378397624676894356')]
def fmt(a): return mp.nstr(a,42)
def low(x):return mp.mpf(x._mpi_[0])
def high(x):return mp.mpf(x._mpi_[1])
def mid(x):return (low(x)+high(x))/2
def widen(x):return mp.mpf('1e-65')*max(1,abs(x))
def arg(x):
    a,b=low(x),high(x)
    return (mp.nstr(a-widen(a),79).encode(),mp.nstr(b+widen(b),79).encode())
def dec(x):return mp.nstr(x,79).encode()
def exact64(a):return iv.mpf(float(a))
def _bounds(x):return [fmt(low(x)),fmt(high(x))]
def magnitude(x):return max(abs(low(x)),abs(high(x)))
def fromout(y):return iv.mpf([float(y[0]),float(y[1])])
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pole(rho):
    h=iv.mpf(1)/40
    x=[60+(j-160+iv.mpf(1)/2)*h for j in range(241)]
    l=[(z-h/2)**2/(h*h*(z*z+h*h/12)) for z in x]
    r=[(z+h/2)**2/(h*h*(z*z+h*h/12)) for z in x]
    # Do not use rho+1/rho-2 near zero: this identity retains the gap.
    neg_lam=(rho-1)**2/rho/h**2 if low(rho)>0 else (rho+1/rho-2)/h**2
    sl=(1-1/rho**2)/h**2
    dl=neg_lam+l[0]+r[0]-l[0]*rho*x[0]/(x[0]-h)
    dl_d=sl-l[0]*x[0]/(x[0]-h)
    for i in range(1,160):
        z=l[i]*r[i-1]
        dl_d=sl+z*dl_d/(dl*dl)
        dl=neg_lam+l[i]+r[i]-z/dl
    dr=neg_lam+l[239]+r[239]-r[239]*rho*x[239]/x[240]
    dr_d=sl-r[239]*x[239]/x[240]
    for i in range(238,159,-1):
        z=r[i]*l[i+1]
        dr_d=sl+z*dr_d/(dr*dr)
        dr=neg_lam+l[i]+r[i]-z/dr
    K1=r[159]/dl;K2=l[160]/dr;D=1-K1*K2; dD=(K1*K2)*(dl_d/dl+dr_d/dr)
    assert low(dD)*high(dD)>0
    return -neg_lam,K1,K2,D,dD
def refine_extremes(a,b):
    a,b=mp.mpf(a),mp.mpf(b)
    sign=lambda q: 1 if low(q)>0 else -1 if high(q)<0 else 0
    s=sign(pole(iv.mpf(a))[3]);assert s*sign(pole(iv.mpf(b))[3])==-1
    while b-a>mp.mpf('1e-59'):
        u=(a+b)/2
        k=sign(pole(iv.mpf(u))[3])
        assert k,'No se puede refinar sin más precisión'
        if k==s:a=u
        else:b=u
    return a,b
def simple_lib(so):
    src=DIR/'intervalo.c'
    subprocess.run(['cc','-O2','-fPIC','-shared','-ffp-contract=off',str(src),'-o',str(so),'-lquadmath','-lm'],check=True)
    lib=ct.CDLL(str(so.resolve()))
    a=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')
    c=ct.c_char_p
    lib.resolvente.argtypes=[ct.c_int]*5+[a,a]+[c]*9+[a,ct.POINTER(ct.c_double)]
    lib.resolvente.restype=ct.c_int
    lib.historia.argtypes=[ct.c_int,ct.c_int,a,a]+[c]*10+[a]
    lib.historia.restype=ct.c_int
    return lib
def harmonic(k):
    x=iv.mpf(k+1)
    y=1/x+1/(2*x*x)+1/(6*x**3)-1/(30*x**5)+1/(42*x**7)
    return y+iv.mpf([-1,0])/(30*x**9)
def boundary(rho,lam,n):
    # Lower edge. FV radial harmonic S_j=sum_{k=j+1}^inf 1/k^2.
    if low(rho)>0:
        # S_n/S_(n-1). mpmath polys evaluated at two high precisions,
        # with independent rigorous midpoint-integral envelope below.
        # Euler-Maclaurin for S_n: integral + half term + B2 + B4 + B6;
        # next term bounds the alternating remainder for x>0.
        S=harmonic
        g=S(n)/S(n-1)
        p=-iv.ln(rho)
        DD=3*n*n+3*n+1
        dr=(iv.mpf(4800)/DD)/(2*n+3)
        diag=3200+iv.mpf(1600)/DD
        def se(x):return (iv.exp(x)-iv.exp(-x))/2
        eta=mp.mpf('1e-8')+2*high(dr*se(p)/(-lam))
        p_super=(1-iv.mpf(eta))*p
        z=-lam-2*diag*se(p_super/2)**2-dr*se(p_super)
        assert low(z)>0, ('superior inferior',z)
        ru=iv.exp(-p_super)
        return low(g*rho)-mp.mpf('1e-66'),high(g*ru)+mp.mpf('1e-66'),('low',rho,ru)
    # Upper edge: alternating symmetric representation, uniform bounds
    # on the exterior Jacobi coefficients, then undo the similarity.
    c=iv.mpf(n)
    D=lambda x:3*x*x+3*x+1
    dmin=iv.mpf(3200);dmax=dmin+1600/D(c)
    amin=iv.mpf(1600);amax=amin/iv.sqrt(1-1/(3*c*c))
    def ratio(d,a):
        u=(lam-d)/(2*a)
        assert low(u)>1,'Haz falta radio mayor para la frontera alta'
        return 1/(u+iv.sqrt((u-1)*(u+1)))
    bot=ratio(dmin,amin);top=ratio(dmax,amax)
    sim=iv.sqrt(D(c-1)/D(c))
    return low(bot*sim)-mp.mpf('1e-66'),high(top*sim)+mp.mpf('1e-66'),('high',top)
def tail_proj(basis,n,trigger,u):
    # Exact tails of the auxiliary weights are a signed geometric times r.
    # For lambda below the band, H_i times two exponentials brackets the
    # radial solution. r_i H_i increases to h; for the alternating weight,
    # summation by parts bounds its signed tail without dividing by 1-|rho|.
    h=iv.mpf(1)/40; i=iv.mpf(n)
    rn=(i-iv.mpf('.5'))*h;rJ=(iv.mpf(2240)+iv.mpf('.5'))*h;rK=(iv.mpf(2480)-iv.mpf('.5'))*h
    rfirst=(i+iv.mpf('.5'))*h
    vals=[]
    cap=lambda z: iv.mpf([-z,z])
    for b in basis:
        rr=exact64(b['rho']); ar=abs(rr); norm=exact64(b['norm'])
        right=exact64(b['tip'][1])*exact64(b['vec'][-1])/rK/norm
        mirror=-exact64(b['tip'][0])*exact64(b['vec'][0])/rJ/norm
        a=right*rr**(n-2480+1)+mirror*rr**(2240+n+1)
        if trigger[0]=='low' and low(rr)>0:
            _,p,r=trigger
            vv=rfirst*harmonic(n)/harmonic(n-1)
            mx=h/harmonic(n-1)
            z=combine(vv*p/(1-rr*p),mx*r/(1-rr*r))
            vals.append(a*z*u)
        elif trigger[0]=='low':
            z=high(2*h/harmonic(n-1))*magnitude(a)*magnitude(u)*mp.mpf('1.00000000000001')
            vals.append(cap(z))
        else:
            t=trigger[1]
            geom=iv.sqrt(rn*rn+h*h/12)
            z=high(geom*t/(1-ar*t))*magnitude(a)*magnitude(u)*mp.mpf('1.00000000000001')
            vals.append(cap(z))
    return vals
def load_payload(root):
    h=json.loads((root/'HUELLAS.json').read_text()); prev=json.loads((DIR/'PAR_RECIBO.json').read_text())
    correction=json.loads((DIR/'FUERZAS.json').read_text())
    for k,v in h['sha256_miembros'].items():assert sha(root/k)==v,k
    pair={}
    for n,hb in h['ramas'].items():
        d=root/n
        assert hb['sha256_archivos_adquisicion']=={k:prev['huellas_y_tiempos']['abierto'][n]['sha256'][k]
             for k in hb['sha256_archivos_adquisicion']}
        x=np.load(d/'tau600.npz'); face=np.load(d/'cara_r60.npy');px=np.load(d/'proyeccion_aux.npy')
        qv=[x[k] for k in ('q','v')]
        for k,a in zip(('q','v'),qv):
            assert hashlib.sha256(a.tobytes()).hexdigest()==hb['sha256_campos_retoma'][k]==correction[n]['retomas']['600']['sha256_'+k],(n,k)
        assert np.array_equal(face[-1],qv[0][:,2400:2402].T) and len(face)==hb['filas']==len(px)
        if n=='adelantada':
            z=np.load(d/'empalme.npz')
            assert np.array_equal(px[384000],z['pre'][6:12])
            px[384000]+=z['salto_q'].T.ravel()
        rr=np.ascontiguousarray(np.vstack(qv)[:,1:])
        pair[n]=(face,px,rr)
    return pair,h
def combine(lo,hi):
    return iv.mpf([min(low(lo),low(hi)),max(high(lo),high(hi))])
def polar(interval):
    a,b=interval
    r=mp.sqrt(min(abs(low(a)),abs(high(a)))**2+min(abs(low(b)),abs(high(b)))**2)
    # Lower bound can round up; pad the printed value.
    rad=[0 if low(x)<=0<=high(x) else min(abs(low(x)),abs(high(x))) for x in interval]
    r=max(mp.mpf(0),mp.sqrt(rad[0]**2+rad[1]**2)-mp.mpf('1e-60'))
    R=mp.sqrt(magnitude(a)**2+magnitude(b)**2)+mp.mpf('1e-60')
    return [fmt(r),fmt(R)]
def cmul(a,b):
    r,i=a; c,s=b
    return r*c-i*s,i*c+r*s
def cadd(a,b):return a[0]+b[0],a[1]+b[1]
def solve(lib,pair,n):
    assert all(vec[2].shape[1]<n for vec in pair.values())
    basis=all_modes(); wi=weights(n,True); aux=np.ascontiguousarray(np.vstack(wi[4:6]))
    pf=[b['vec'][159:161] for b in basis]
    result={}
    for name,lo,hi in BR:
        lo,hi=refine_extremes(lo,hi)
        rho=iv.mpf([lo,hi]); lam,k1,k2,D,dD=pole(rho)
        g0,g1,trigger=boundary(rho,lam,n)
        corners=[pole(iv.mpf(lo))[3],pole(iv.mpf(hi))[3]]
        assert (low(corners[0])>0 and high(corners[1])<0) or (high(corners[0])<0 and low(corners[1])>0)
        alpha=[exact64(b[1])-k2*exact64(b[0]) for b in pf]
        sr=[*arg(-lam if name=='inferior' else lam-6400),*arg(k2)]
        vals={}
        for branch,(qq,px,rv) in pair.items():
            base=rv[:3].astype(np.longdouble)
            aux_part=aux[:,:base.shape[1]].astype(np.longdouble)
            sums=aux_part@base.T
            norms=abs(aux_part)@abs(base.T)
            nr=np.longdouble(5*base.shape[1])*np.finfo(np.longdouble).eps*norms
            p0_certificate=[[iv.mpf([mp.mpf(str(x))-abs(mp.mpf(str(y)))-mp.mpf('1e-60'),
                                     mp.mpf(str(x))+abs(mp.mpf(str(y)))+mp.mpf('1e-60')])
                             for x,y in zip(a,b)] for a,b in zip(sums,nr)]
            outs=[]
            signs=[];details=[]
            for g in (g0,g1):
                out=np.empty((6,4),np.float64);pivot=ct.c_double()
                code=lib.resolvente(n,6,1 if trigger[0]=='low' else -1,rv.shape[1],P,rv,aux,*sr,dec(g),
                            *arg(alpha[0]),*arg(alpha[1]),out,ct.byref(pivot))
                if code<1:raise ArithmeticError((name,n,branch,'pivote',code))
                outs.append(out);signs.append(code);details.append(pivot.value)
            assert signs[0]==signs[1],(name,n,'polo físico entre extremos')
            w=[]
            for j in range(6):
                ik=combine(*(fromout(a[j]) for a in outs))
                u=combine(*(fromout(a[j,2:]) for a in outs))
                tv=tail_proj(basis,n,trigger,u)
                t=-sum(a*b for a,b in zip(alpha,tv))
                w.append((ik+t+iv.mpf(['-1e-63','1e-63']),t))
            bv=[w[i][0] for i in range(6)]
            vals[branch]={'min_pivot':details,'det_signo_intervalo':signs[0], 'resolventes':[dict(intervalo=_bounds(a),proyeccion_exterior_intervalo=_bounds(b)) for a,b in w]}
            cfg=vals[branch]['canales']={}
            for f,m in enumerate((1,100)):
                cfg[str(m)]={}
                cs=1-(m*m+lam)*iv.mpf('.001')**2/2
                for sigma in (1,-1):
                    sn=sigma*iv.sqrt(1-cs*cs)
                    amp=iv.mpf('.001')**2/(iv.mpf('.025')**2)*(1-1/rho**2)/(2*sn*dD)
                    p0=np.empty(8,dtype=float)
                    n600=len(qq)-1
                    assert lib.historia(n600,f,qq,px,*arg(k2),*arg(alpha[0]),*arg(alpha[1]),*arg(cs),*arg(sn),p0)==0
                    hist=fromout(p0[:2]),fromout(p0[2:4])
                    rot=fromout(p0[4:6]),fromout(p0[6:])
                    # Avoid rounding the retoma local subtraction outside an interval.
                    def sample(i):
                        return exact64(qq[-1,1,i])-k2*exact64(qq[-1,0,i])-alpha[0]*p0_certificate[0][i]-alpha[1]*p0_certificate[1][i]
                    if m==1:
                        x=(sample(0)/2+bv[3]*1000+bv[1]*sn*10**6,
                           sample(1)/2+bv[4]*1000-bv[0]*sn*10**6)
                    else:x=(sample(2)/2+bv[5]*1000,-bv[2]*sn*10**6)
                    post=cmul(rot,x); total=cadd(hist,post)
                    res=-amp*total[1],amp*total[0]
                    nonzero=any(low(k)>0 or high(k)<0 for k in res)
                    cfg[str(m)][str(sigma)]={'historia':[_bounds(a) for a in hist],
                        'tras_retoma':[_bounds(a) for a in post],
                        'numerador':[_bounds(a) for a in total], 'residuo':[_bounds(a) for a in res],
                        'modulo_residuo':polar(res),'excluye_cero':nonzero,
                        'cos':_bounds(cs),'sin':_bounds(sn)}
        result[name]={'rho':[mp.nstr(low(rho),68),mp.nstr(high(rho),68)],'lambda':_bounds(lam),'K1':_bounds(k1),'K2':_bounds(k2),'D_derivada':_bounds(dD),
                      'frontera_q':[fmt(g0),fmt(g1)],'ramas':vals}
    return result
def main():
    root=Path(sys.argv[1]); n=int(sys.argv[2]); out=Path(sys.argv[3])
    pp,h=load_payload(root)
    lib=simple_lib(out.parent/'intervalo.so')
    a=solve(lib,pp,n)
    ans=dict(celdas=n,intervalos=a,huellas_input=h['sha256_miembros'],pasos_M2_nuevos=0)
    out.write_text(json.dumps(ans,indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main()
