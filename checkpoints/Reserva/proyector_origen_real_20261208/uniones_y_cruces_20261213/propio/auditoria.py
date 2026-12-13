"""Auditoría independiente del signo de hoja, las dos proyecciones y el reloj."""
from nodos import *
from verificar import check
def schur():
    from sympy import I as ii, Matrix, Rational as Q, zeros, simplify
    n=9;jmax=n-1
    rho=[Q(3,4),-Q(5,7)]
    count=0
    for z in (Q(3,5)+ii*Q(4,5),Q(3,5)-ii*Q(4,5)):
        ev=2-z-1/z
        al=[Q(0)]+[1+Q(1,4*j*j-1) for j in range(1,n)]
        mu=[1+Q(1,3*(2*j+1)**2) for j in range(n)]
        A=zeros(n)
        for j in range(n):
            A[j,j]=2+Q(2,(2*j+1)**2)-ev*mu[j]
            if j:
                A[j,j-1]=A[j-1,j]=-al[j]
        A[jmax,jmax]-=z
        # Exterior libre desde J, observadores de razón mixta. El peso en
        # j>J se contrae con la prolongación de la solución de retoma.
        assert A.T==A
        f=Matrix([Q((-1)**j,7+j) for j in range(n)])
        x=A.inv()*f
        for s in (0,1):
            o=Matrix([Q((s+1)*(-1)**j,(j+1)*17) for j in range(n)])
            tail=sum(Q((-1)**j,s+j+6)*u*z/(1-u*z) for j,u in enumerate(rho))
            ob=o.copy();ob[jmax]+=tail
            y=A.T.inv()*ob
            a=(o.T*x)[0]+tail*x[jmax];b=(y.T*f)[0]
            assert simplify(a-b)==0
            count+=1
    return count
def faces(path):
    result={};r=I('.020001')
    for tag in labs:
        with np.load(path/tag/'tau600.npz') as npz:q,v=[npz[k][:,2400:2402] for k in ('q','v')]
        out={}
        for name,m in [('Phi',1),('chi',100)]:
            w=iv.sin(theta(r,m))/h
            data=[]
            for j in range(2):
                comp=lambda d:Z(I(float(d[0,j])),I(float(d[1,j]))) if m==1 else Z(I(float(d[2,j])))
                a,b=comp(q),comp(v)
                amp={j0:j0*(b-i*j0*w*a)/(2*w) for j0 in (-1,1)}
                x=i*sum(amp.values());y=i*sum(-i*k*w*u for k,u in amp.items())
                check(a,x);check(b,y)
                data.append(dict(q=pair(a),v=pair(b),recuperados=[pair(x),pair(y)]))
            out[name]=data
        result[tag]=out
    return result
def laplace_bound():
    # Factorización exacta en cada hoja. Las desviaciones numéricas sólo prueban
    # la identidad; la desigualdad se obtiene de |sinh(a+i b)|>=|sin b|.
    results=[]
    for v in ('1e-4','0.02','1.55','3.14'):
        u=M(v)
        for sg in (-1,1):
            p=u+mp.j*M('.12')*mp.sin(u)
            z=mp.exp(sg*mp.j*p)
            for tt in ('1e-10','0.61','28'):
                t=M(tt)
                l=-mp.expm1(-t)*(1-z*z*mp.exp(-t))/(z*mp.exp(-t))
                r=4*mp.sinh(t/2)*mp.sinh(t/2-sg*mp.j*p)
                assert abs(l-r)<M('1e-141')
                results.append(abs(l-r))
    return mp.nstr(max(results),10)
def main():
    raw,out=map(Path,sys.argv[1:3])
    save(out/'AUDITORIA_NUEVA.json',dict(schur_racional=schur(),dos_hojas_laplace=laplace_bound(),
      normalizacion_en_caras_reales=faces(raw),cambio_convencion='multiplicar por i antes de mezclar con fuerza',
      modo3_restaurado_una_vez=True,confirma_todo_el_contorno_W=False))
if __name__=='__main__':main()
