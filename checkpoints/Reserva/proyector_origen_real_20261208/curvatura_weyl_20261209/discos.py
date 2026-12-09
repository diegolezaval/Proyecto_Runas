"""Uniform holomorphic factor bound; no time evolutions."""
import sys,json
from pathlib import Path
import numpy as np
import mpmath as mp
from mpmath import iv
from larga import I,B,hi,lo,jet
from datos import prepare,project_weights
from geometria import c_init
from curvatura import up
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
from modos import all_modes
from calcular import load_payload
mp.mp.dps=115;iv.dps=95
L=np.longdouble
E=I('1.563e-12')
krho=I('1.251e-6')
def num(x):return I(str(x))
def pad(a):return num(a)*I('1.000001')+I('5e-26')
def absnp(v):return np.abs(v)
def collar():
    rr=krho; h=I(1)/40
    x=[60+(j-160+I(1)/2)*h for j in range(241)]
    l=[(v-h/2)**2/(h*h*(v*v+h*h/12)) for v in x]
    r=[(v+h/2)**2/(h*h*(v*v+h*h/12)) for v in x]
    dr=1600*rr**2/(1-rr)
    u=-6400+l[0]+r[0]+l[0]*x[0]/(x[0]-h)
    er=dr+l[0]*rr*x[0]/(x[0]-h)
    def step(p,err,b,c):
        q=abs(p)
        assert lo(q-err)>0
        return b-c/p,dr+c*err/(q*(q-err))
    for j in range(1,160): u,er=step(u,er,-6400+l[j]+r[j],l[j]*r[j-1])
    v=-6400+l[239]+r[239]+r[239]*x[239]/x[240]
    es=dr+r[239]*rr*x[239]/x[240]
    for j in range(238,159,-1):v,es=step(v,es,-6400+l[j]+r[j],r[j]*l[j+1])
    u0,v0=r[159]/u,l[160]/v
    rad=lambda z,p,a:z*a/(abs(p)*(abs(p)-a))
    d1,d2=rad(r[159],u,er),rad(l[160],v,es)
    D=abs(1-u0*v0)-abs(u0)*d2-abs(v0)*d1-d1*d2
    assert lo(D)>0
    return v0,d2,D
def analytic_tail(rho):
    full,cut=jet(-rho,1,0)
    q=E/I('1e-8')
    # Cauchy majorant 1e9 on the |e|=1e-8 disk, for full and
    # cut sum, as for the corresponding real evaluation.
    err=lambda row:sum(abs(c)*E**l for l,c in enumerate(row) if l)+I('1.000001e9')*q**8/(1-q)
    return (full[0],err(full)),(cut[0],err(cut))
def main():
    pair,man=load_payload(Path(sys.argv[3])); b=all_modes()
    raw=prepare(pair,b)
    n=1000000
    sol=c_init(); ref=np.empty(n,dtype=L); yn=np.empty_like(ref)
    sol.reg(n,np.array([np.sqrt(L(192000)),0],dtype=L),ref,yn)
    assert np.max(yn)<405 and 224.20<yn[1024]<224.21
    assert abs(ref[2399]/np.sqrt(L(192000))-L('0.01411686475047246607'))<L('1e-16')
    assert abs(ref[2400]/np.sqrt(L(192000))-L('0.01411604851865410416'))<L('1e-16')
    t=np.arange(n,dtype=L)+1
    B0=L(1025)*L(1026)/2
    ea=L('1.563e-12')
    early=np.minimum(t,L(1025))
    # Product bound 750 to threshold anchor and 4 afterwards. Variation
    # of constants uses the reference Y0 in every insert, preserving sign.
    eY=4*(L('1e-5')+405*ea*(3750*early*(early+1)/2+L('1.56')*np.maximum(0,t*(t+1)/2-B0)))
    eq=2*eY/np.sqrt(t)
    W,_=project_weights(b,n,symmetric=False)
    Sshort=num(W[0]@ref)
    kort=b[0];r0=abs(I(float(kort['rho'])))
    norm=I(float(kort['norm']))
    cl=abs(I(float(kort['tip'][0]))*I(float(kort['vec'][0]))/I('2240.5')/norm)
    cr=abs(I(float(kort['tip'][1]))*I(float(kort['vec'][-1]))/I('2479.5')/norm)
    r=r0*iv.exp(I('2.5e-7'));assert hi(r)<1
    shorttail=I('1e6')*(cl*r0**(n+2241)+cr*r0**(n-2479))*iv.exp(I('2.5e-7')*n)*(iv.sqrt(I(n+1))/(1-r)+1/(1-r)**I('1.5'))
    eshort=pad(absnp(W[0])@eq)+I('5e-11')+shorttail
    large=b[1];rho=I(float(large['rho']));norm=I(float(large['norm']))
    (ca,ea0),(cb,eb)=analytic_tail(rho)
    cl=I(float(large['tip'][0]))*I(float(large['vec'][0]))/I('2240.5')/norm
    cr=I(float(large['tip'][1]))*I(float(large['vec'][-1]))/I('2479.5')/norm
    jx=np.arange(2480,dtype=L); ww=np.empty(2480,dtype=L)
    ww[:2240]=L(hi(cl))*L(large['rho'])**(2240-jx[:2240])*(jx[:2240]+L('.5'))
    ww[2240:]=large['weights']*large['vec']/L(large['norm']);ww[1::2]*=-1
    nu=iv.sqrt(I(192000)); wl=nu*cl*rho**2241;wr=nu*cr*rho**(-2479)
    Slong=num(ww@ref[:2480])+wr*cb-wl*ca
    elong=pad(absnp(ww)@eq[:2480])+abs(wr)*eb+abs(wl)*ea0
    v0,d2,D=collar()
    a0,a1=(I(float(v['vec'][159])) for v in b)
    f0=I(float(b[0]['vec'][160]))-v0*a0
    f1=I(float(b[1]['vec'][160]))-v0*a1
    j=2400
    qproj=-num(ref[j-1])-a0*Sshort-a1*Slong
    eproj=pad(eq[j-1])+abs(a0)*eshort+abs(a1)*elong
    # Contract the constant collar and both projector weights with the
    # same signed regular column. Difference q_even-q_alternating uses P_j/j².
    N0=num(ref[j]-ref[j-1])+(1+v0)*num(ref[j-1])-f0*Sshort-f1*Slong
    errN=pad(2*np.sqrt(L(j+1))*eY[j]/L(j*j))+I('2e-13')+abs(1+v0)*pad(eq[j-1])+abs(f0)*eshort+abs(f1)*elong
    N=abs(N0)+errN+d2*(abs(qproj)+eproj)
    filt=(1-E/4)**(-24) # lambda/6400=1-e/4
    out={}
    for pn,ob in raw.items():
        *_,A,err,obs,ws,alt=ob
        # S=sum p_j b_j with p_j=√w_j y_j. Inputs in alternating
        # symmetric coordinates; retain actual signs until pair contraction.
        length=A.shape[1]; jx=np.arange(length,dtype=L)
        pm=ref[:length]*ws
        er=eq[:length]*ws
        S=A@pm
        Eu=absnp(A)@er+err*np.sqrt(np.sum((absnp(pm)+er)**2,dtype=L))
        Eu+=np.sum(absnp(A*pm),axis=1,dtype=L)*L('1e-12')
        af={}
        for m,field,ss in [(1,'Phi',(0,1)),(100,'chi',(2,))]:
            def combine(off):
                s=iv.mpc(num(S[off+ss[0]]),num(S[off+ss[1]]) if len(ss)>1 else 0)
                return abs(s)+sum(pad(Eu[off+i]) for i in ss)
            q,v=combine(0),combine(3)
            # sin(theta)=2a sqrt(1-a²), a²=(m²+lambda)/4e6.
            a2=(m*m+6400*(1+E/4))/4000000
            vel=2000000*iv.sqrt(a2*(1+a2))
            # |theta(zeta)-theta(0)| <= 0.02 |e| for either mass.
            phase=iv.exp(I('.02')*E*(len(pair[pn][0])-1))
            H=phase*filt*(vel*q+1000*v)
            # 2 signs x 2 sheets, same uniform modulus bound on each.
            total=4*N*H/(2*iv.pi*D)
            af[field]={'S_q':up(q),'S_v':up(v),'H':up(H),'F_suma_hojas_signos':up(total)}
        out[pn]=af
    res={'N0':up(abs(N0)),'N_en_disco':up(N),'N_error_sin_variacion_de_collar':up(errN),
         'shorttail':up(shorttail),'error_corto':up(eshort),'error_largo':up(elong),
         'D_inferior':mp.nstr(lo(D)*(1-mp.mpf('1e-12')),18),
         'delta_K2':up(d2),'pulsos':out,'nuevas_evoluciones_M2':0}
    Path(sys.argv[4]).write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
