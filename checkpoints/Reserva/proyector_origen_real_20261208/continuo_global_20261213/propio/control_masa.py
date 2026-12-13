"""Comprueba la escala de masa en las dos mallas. Sólo los intervalos de masa.py justifican el recuadro."""
from integral import *
def aug(f):
    return complex(*[float(avg(x)) for x in f])
def compare(raw,p,refs):
    # y = theta - theta0, sin restar ángulos próximos
    m=100
    sy=1
    z=angle(p,m);t=angle(ld(0),m)
    y=2*np.arcsin(ld('.0016')*np.sin(p/2)**2/np.sin((z+t)/2))
    beta=ld('.8')/(np.sin(t)*1000)
    rho=1-eps0;b=beta*eps0**2/rho;limit=ld('1.28e-19')
    j=np.argmin(abs(p-eps0))
    rr=raw[:,sy,:,0];ds=raw[:,sy,:,1]
    A=rr[j]*float(np.sqrt(beta)*(eps0**2+4*rho*np.sin(p[j]/2)**2)/np.sin(p[j]))
    Z=ds/np.sqrt(y.astype(float))[:,None]
    out={'p':float(p[j]),'A_por_pulso':decimal(A.view('d').reshape(2,2)),
         'Z_por_pulso':decimal(np.stack((Z[j].real,Z[j].imag),axis=1))}
    if refs:
        err=[]
        ix=(y<limit)&(p>eps0/10)
        for k in (0,1,2):
            r=refs['pulsos'][tags[k]]['salto'] if k<2 else refs['salto_de_la_diferencia']
            ar=aug(r['A']);zr=aug(r['Z'])
            av=A[k] if k<2 else A[1]-A[0]
            zv=Z[ix,k] if k<2 else Z[ix,1]-Z[ix,0]
            da=abs(av-ar);dz=max(abs(zv-zr))
            width=np.linalg.norm([float(ld(v[1])-ld(v[0]))/2 for v in r['A']])
            err.append(dict(desvio_A=float(da),radio_circunscrito_A=float(width),
                            desvio_Z=float(dz),radio_Z=float(r['radio_Z'])))
            assert dz<float(r['radio_Z'])
        out['desvios']=err
    # La integral real se contrasta sobre la variable log(y/b) sin usar antiderivadas.
    top=float(np.log(limit/b))
    left=max(-60.,float(np.log(y.min()/b))+1.e-9)
    out['log_inicial']=left
    for n in (128,224):
        x,w=np.polynomial.legendre.leggauss(n)
        v=(top+left)/2+(top-left)/2*x
        u=np.exp(v)
        kern=u*((1-u)/2+1j*np.sqrt(u))/(1+u)**2
        tab=np.log((y/b).astype(float))
        vals=np.array([np.interp(v,tab,Z[:,k]) for k in [0,1]])
        z=(np.conj(vals)*A[:,None]*kern)@w*((top-left)/2)
        f=float(2*C*dt**2*pi*np.sin(t)*1000*(1-ld('.005')/3)/rho)
        out['integral_'+str(n)]=decimal(f*np.array([z.real[0],z.real[1],(z[1]-z[0]).real]))
    return out
def main():
    repo,folder,ev=map(Path,sys.argv[1:4])
    refs=data(repo/path/'cola_pareada_20261212/paquete/Reserva_cola_pareada_db593dbc/evidencia/COLA.json')['rampas'][0]['versiones']['constante']
    res=data(ev/'MASA.json')['envolvente_M']
    diag={}
    for g in ('g1','g2'):
        d=folder/g
        p=np.load(d/'p.npy').ravel()
        ix=p<1e-8;p=p[ix]
        X=np.load(d/'chi.npy',mmap_mode='r')[ix]
        F=np.load(d/'chi_F.npy',mmap_mode='r')[ix]
        row=dict(libre=compare(X,p,refs),juntos=compare(X+F,p,None))
        for i,tag in enumerate(tags+['adelantada-original']):
            v=row['libre']['integral_224'][i]
            assert float(res[tag][0])<=v<=float(res[tag][1]),(tag,v,res[tag])
        diag[g]=row
        print(g,row['libre']['integral_224'],row['juntos']['integral_224'])
    save(ev/'CONTROL_MASA.json',dict(mallas=diag,
        alcance='Integral de prueba con coeficientes estimados del salto en las dos mallas. Columnas original, adelantada y contraste. El caso juntos no tiene intervalo físico.'))
if __name__=='__main__':main()
