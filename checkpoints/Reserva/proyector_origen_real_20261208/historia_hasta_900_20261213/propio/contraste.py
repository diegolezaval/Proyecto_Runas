"""Controles que usan las mallas como comprobación y las cajas de salto como referencia."""
from cuenta import *
def two(v):
    return decimal(np.stack([v.real,v.imag],axis=-1))
def mid(r):
    return complex(*map(lambda z:float(avg(z)),r))
def franja(pp,src,ev):
    p=pp.ravel();ix=p<ld('8e-8')
    p=p[ix];raw=np.load(src/'chi.npy',mmap_mode='r')[ix]
    theta=angle(p,100);theta0=angle(ld(0),100)
    y=2*np.arcsin(ld('.0016')*np.sin(p/2)**2/np.sin((theta+theta0)/2))
    beta=ld('.8')/(1000*np.sin(theta0));rho=1-eps0;d=beta*eps0**2/rho
    j=int(np.argmin(abs(p-eps0)))
    A=raw[j,1,:,0]*float(np.sqrt(beta)*(eps0**2+4*rho*np.sin(p[j]/2)**2)/np.sin(p[j]))
    Z=raw[:,1,:,1]/np.sqrt(y.astype(float))[:,None]
    res=dict(p=float(p[j]),A=two(A),Z=two(Z[j]))
    box=data(ev/'UMBRAL.json')['envolvente_M']
    ref=data(ev/'SALTO.json')
    us=np.log(np.asarray(y/d,float))
    for q in (0,4):
        lim=ld('1.28e-19')*4**q
        use=(y<lim)&(p>eps0/10)
        pct=[];adiff=[]
        for r in ref:
            b=next(k for k in r['franjas'] if k['j']==q)
            for k,name in enumerate(tags+['resta']):
                f=b[name];a=mid(f['A']);z=mid(f['Z'])
                val=A[k] if k<2 else A[1]-A[0]
                zval=Z[use,k] if k<2 else Z[use,1]-Z[use,0]
                pct.append(float(max(abs(zval-z))/float(f['radio_Z'])))
                adiff.append(float(abs(val-a)))
        assert max(pct)<1 and max(adiff)<1e-11
        row=dict(fraccion_max_radio_Z=max(pct),desvio_A=max(adiff))
        upper=float(np.log(lim/d));lower=max(-61.,float(us[0])+1e-10)
        for n in (128,240):
            s,w=np.polynomial.legendre.leggauss(n)
            v=(upper+lower)/2+(upper-lower)*s/2;u=np.exp(v)
            kern=u*((1-u)/2+1j*np.sqrt(u))/(1+u)**2
            zval=np.array([np.interp(v,us,Z[:,l]) for l in (0,1)])
            g=(np.conj(zval)*A[:,None]*kern)@w*((upper-lower)/2)
            f=float(2*C*dt**2*pi*np.sin(theta0)*1000/rho)
            values=decimal(f*np.array([g.real[0],g.real[1],(g[1]-g[0]).real]))
            row[str(n)]=values
            if n==240:
                for v,name in zip(values,tags+['resta']):
                    lo,hi=map(float,box[str(q)][name])
                    assert lo<=v<=hi,(name,lo,v,hi)
        res[str(q)]=row
    return res
def terminal(pp,src,ev,m):
    # Síntesis directa de las caras, sin la retirada de B. Mismo trapecio nativo.
    p=pp.ravel();theta=angle(p,m)
    # Usar pesos de Lobatto en los nodos originales
    _,s,_,_,_=rules(pp.shape[1]-1)
    W=(s[::2]*(pp[:,-1]-pp[:,0])[:,None]/2).ravel()
    W*=ld('1.6')*np.sin(p)/(1000*np.sin(theta))
    ref=np.load(src/('Phi.npy' if m==1 else 'chi.npy'))
    ret=[]
    for tick in [-1,0,1]:
        v=np.zeros((2,2),cd)
        for l,sy in enumerate((-1,1)):
            v+=np.einsum('i,ijk->jk',W*zed(-sy*(N0+tick)*theta),ref[:,l])
        v[:,1]+=K0*v[:,0]
        ret.append(1j*v)
    v0=ret[1];vel=(ret[2]-ret[0])/(2*h)
    F=C*(1 if m==1 else .5)*np.real(np.sum(vel,axis=1).conj()*(v0[:,0]-v0[:,1]))
    Q=2*C*np.imag(v0[:,1].conj()*v0[:,0]) if m==1 else np.zeros(2)
    return np.stack([F,Q])
def main():
    folder,ev=map(Path,sys.argv[2:4])
    pre=data(ev/'PREFIJO.json')['datos']
    first=np.array([pre[t]['21']['muestras'][1][:2] for t in tags],ld).T
    checks={}
    for j in ('1','2'):
        src=folder/('j'+j);pp=np.load(folder/('m'+j)/'p.npy')
        z=franja(pp,src,ev)
        out=sum(terminal(pp,src,ev,m) for m in [1,100])
        print('masa y unión',j,z['4'],decimal(out-first))
        checks[j]=dict(umbral=z,continuo_con_B=decimal(out),prefijo=decimal(first),diferencia=decimal(out-first))
    save(ev/'CONTRASTE.json',dict(alcance='Diagnóstico de unión con el continuo que incluye B. Filas E,Q y columnas original, adelantada. El prefijo conserva los modos. No equivalen en general.',mallas=checks))
if __name__=='__main__':main()
