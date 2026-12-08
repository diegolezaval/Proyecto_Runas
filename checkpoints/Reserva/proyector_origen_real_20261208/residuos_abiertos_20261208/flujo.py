"""Signed pole-only flow, boundary primitive, cross terms on fixed cuts."""
import json,sys
from pathlib import Path
import mpmath as mp
from mpmath import iv
mp.mp.dps=100;iv.dps=90
src=Path(sys.argv[1]);a=json.loads(src.read_text())
C=4*iv.pi*3600/iv.mpf('.025')
dt=iv.mpf('.001');center=iv.mpf('63.209155810178025')
def ends(x):return [mp.mpf(x._mpi_[0]),mp.mpf(x._mpi_[1])]
def widen(x):
    L,U=map(mp.mpf,x)
    d=mp.mpf('2e-41')*max(mp.mpf('1e-60'),abs(L),abs(U))
    return iv.mpf([L-d,U+d])
def num(x):return [mp.nstr(v,28) for v in ends(x)]
def cn(x):return iv.mpc(widen(x[0]),widen(x[1]))
def absmax(x):return max(map(abs,ends(x)))
def conj(x):return iv.mpc(x.real,-x.imag)
def nz(i,j):return i['group']!=j['group'] or i['sign']!=j['sign']
def zfor(x,y):return conj(x['z'])*y['z'] if nz(x,y) else iv.mpc(1)
def sums(z,e,l,u,same):
    if same:
        N=u-l+1
        return [N,iv.mpf(N*(l+u))/2]
    z0=z**l;L=u-l+1
    S=z0*(1-z**L)/(1-z)
    T=l*S+z0*(z-L*z**L+(L-1)*z**(L+1))/(1-z)**2
    return S,T
def stats(x,y,start,l,u):
    h0=iv.mpf(start)-center
    z=zfor(x,y)
    S,T=sums(z,0,l,u,not nz(x,y))
    Sz=(z**l+z**u)/2
    Tz=(l*z**l+u*z**u)/2
    s=(S-Sz)*dt;t=(h0*(S-Sz)+dt*(T-Tz))*dt
    sigma=x['mass']
    gamma=1 if sigma==1 else iv.mpf('.5')
    ex=C*gamma*conj(x['v']*x['f']*(x['K']+1))*y['f']*(1-y['K'])
    q=2*C*conj(x['f']*x['K'])*y['f'] if sigma==1 else iv.mpc(0)
    eqm=((ex*s).real,(q*s).imag,(ex*t).real)
    px=C*gamma/2*(1-x['K']*y['K'])*conj(x['f']*x['z'])*y['f']
    aa=(h0+l*dt)/2;bb=(h0+u*dt)/2
    border=(px*(bb*z**u-aa*z**(l-1))).real
    ss,_=sums(z,0,l,u-1,not nz(x,y))
    interior=-(px*(dt*ss+aa*z**l-bb*z**(u-1))).real
    return eqm,border,interior
out={}
for name,t0 in [('original',0),('adelantada',-384)]:
    modes=[]
    for mass in (1,100):
        for group,q in a['intervalos'].items():
            for sign,c in q['ramas'][name]['canales'][str(mass)].items():
                s=widen(c['sin']);cc=widen(c['cos'])
                modes.append(dict(group=group,mass=mass,sign=sign,z=iv.mpc(cc,-s),v=iv.mpc(0,-s/dt),f=cn(c['residuo']),K=widen(q['K1'])))
    out[name]={}
    for lo,hi in [(600,700),(700,800),(800,899.999),(900,1000)]:
        # Quantification on finite cuts only; a persistent term doesn't have an
        # arbitrarily truncatable first moment. Do not infer a tail bound.
        l=round((lo-t0)*1000);u=round((hi-t0)*1000)
        fields={}
        for label in ('inferior','superior','cruce_de_polos'):
            rows=[]
            for x in modes:
                for y in modes:
                    if x['mass']!=y['mass']:continue
                    keep=(x['group']!=y['group']) if label=='cruce_de_polos' else (x['group']==label==y['group'])
                    if keep:rows.append(stats(x,y,t0,l,u))
            eqm=[sum(r[0][i] for r in rows) for i in range(3)]
            bd=sum(r[1] for r in rows); interior=sum(r[2] for r in rows)
            if label!='cruce_de_polos':
                # Real common vector for each pole and mass: its own charge
                # is identically zero. Its oblique energy moment also vanishes.
                assert ends(eqm[2]-bd-interior)[0]<=0<=ends(eqm[2]-bd-interior)[1]
                eqm[1]=iv.mpf(0)
            fields[label]={'EQM':list(map(num,eqm)),'M_borde':num(bd),'M_interior_por_partes':num(interior),
                           'M_parte_oblicua':num(eqm[2]-bd-interior) if label=='cruce_de_polos' else num(iv.mpf(0))}
        out[name][str(lo)+'_'+str(hi)]=fields
Path(sys.argv[2]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
