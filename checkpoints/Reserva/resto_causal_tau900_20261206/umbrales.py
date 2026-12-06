"""State-only diagnostics: weighted moments, FV upper-edge eigenvalue count and source norms."""
import sys,json
from pathlib import Path
import numpy as np
from adquirir import ensayo
def run(d):
    ensayo.RADIUS=1024;g=ensayo.Grid(.025)
    m1,m2,l,b,c=g.theta
    i=np.searchsorted(g.r,60)
    eig={}
    # Sturm count for the exact symmetric FV kinetic stencil. Shift just above 4/h².
    diag=g.lo+g.hi; off2=g.lo[1:]*g.hi[:-1]
    for eps in (.1,.001,1e-5,1e-7):
        shift=4/g.dx**2+eps
        x=diag[0]-shift; count=int(x>0); minp=abs(x)
        for j in range(1,g.n):
            x=diag[j]-shift-off2[j-1]/x; count+=int(x>0);minp=min(minp,abs(x))
        eig[str(eps)]={'eigenvalores_por_encima':count,'pivote_min_abs':float(minp)}
    def stats(z,start):
        xx=abs(z[start:]);w=g.w[start:]
        return [float(xx.max()),float(w@xx),float(np.sqrt(w@(xx**2)))]
    states={}
    for name in ('original','adelantada'):
        states[name]={}
        for t in (600,900):
            with np.load(d/f'{name}_s{t}.npz') as f:
                a,b0,z=f['q'][:,1:-1]; av,bv,zv=f['v'][:,1:-1]
            p=a+1j*b0;pv=av+1j*bv;den=abs(p)**2
            f=-(2*l*den+b*z+.5*c*z*z)*p
            k=-(b+c*z)*den
            ans={}
            for key,q,v,source,mu2 in [('Phi',p,pv,f,m1),('chi',z,zv,k,m2)]:
                sigma=np.sqrt(mu2)*np.sqrt(1-.001**2*mu2/4)
                moment={}
                for s in (1,-1):
                    x=.5*(q+s*v/(1j*sigma))
                    # For the regular FV eigenfunction normalized by psi[0]=1:
                    # |psi_j(k)-1| <= exp(k^2 h^2 j(j+1)/6)-1 (Volterra + Gronwall).
                    # This bounds the transform against the REGULAR solution, not its
                    # scattering normalization, causal projection, or the memory.
                    j=np.arange(g.n,dtype=float)
                    kmax=1/1024
                    growth=np.expm1(kmax**2*g.dx**2*j*(j+1)/6)
                    ma=mu2+kmax**2; sigma_k=np.sqrt(ma)*np.sqrt(1-.001**2*ma/4)
                    change=float((g.w*growth)@abs(x)+.5*(g.w*(1+growth))@abs(v)*abs(1/sigma-1/sigma_k))
                    moment[str(s)]={'momento_con_signo':[float((g.w@x).real),float((g.w@x).imag)],
                        'cota_cambio_proyeccion_regular_para_k_hasta_1_sobre_1024':change,
                        'cota_abs_proyeccion_regular_en_banda':float(abs(g.w@x)+change),
                        'momento_absoluto':float(g.w@abs(x)),'momento_absoluto_r2':float((g.w*g.r**2)@abs(x))}
                ans[key]={'campo_ext_normas_max_L1_L2':stats(q,i),'velocidad_ext_normas_max_L1_L2':stats(v,i),
                          'fuente_ext_normas_max_L1_L2':stats(source,i),'momentos_fv_estado_no_direccionales':moment,
                          'normas_cola_r960':stats(q,np.searchsorted(g.r,960)),
                          'normas_ultima_celda':stats(q,g.n-1)}
            loc=(abs(pv)**2+abs(p)**2+.5*abs(zv)**2+.5*m2*abs(z)**2)
            grad=np.abs(np.diff(p))**2+.5*np.diff(z)**2
            ans['energia_cuadratica_tras_radios']={}
            for radius in (900,950,960,1000,1012):
                j=np.searchsorted(g.r,radius)
                ans['energia_cuadratica_tras_radios'][str(radius)]=float(4*np.pi*(g.w[j:]@loc[j:]+g.c[j:]@grad[j:]+g.wall*(abs(p[-1])**2+.5*abs(z[-1])**2)))
            states[name][str(t)]=ans
    return {'theta':g.theta.tolist(),'sturm_R1024_umbral_superior_desplazamiento':eig,'retomas':states,
        'nota':'Los momentos de estado y las normas instantáneas de fuente no son cotas del espectro causal ni de las fuentes futuras.'}
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1])),indent=2,sort_keys=True))
