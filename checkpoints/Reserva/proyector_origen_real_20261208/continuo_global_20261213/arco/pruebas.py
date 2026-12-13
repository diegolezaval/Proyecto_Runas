"""Control independiente de la delta de Dirac y del signo del valor principal."""
from continuo import *
def main():
    root=Path(sys.argv[1])
    cases={}
    with tempfile.TemporaryDirectory() as tmp:
        so=lib(tmp)
        for N in (900000,900128):
            for nn in (64,128):
                x=(np.arange(2*nn)+.25)*np.pi/nn-np.pi
                a=np.exp(1j*x)
                u=np.tan(x/2)
                v=dict(H=np.column_stack([u,0*u]),ang=a,w=x*0+2*np.pi/nn,diag=x*0+np.pi/nn,
                    odd=np.arange(2*nn)%2)
                k=np.arange(-9,14)
                for idx in [-4,-1,0,1,7,99]:
                    def put(z,d=False):
                        return np.exp(1j*x[:,None]*k)@((1j*(N+k)[:,None]*z) if d else z)/(2*np.pi)
                    F=(1+1j)*np.stack([1-k/24,.25+k/21],axis=1)
                    G=(1-.5j)*np.stack([k/15,.6+k/32],axis=1)
                    if idx!=99:
                        F*=np.array(k==idx)[:,None];G*=np.array(k==idx)[:,None]
                    Y,Z=[np.column_stack([p,p[:,1]-p[:,0]]) for p in (F,G)]
                    v['F']=np.hstack([put(Y),put(Y,True),put(Y)])
                    v['G']=np.hstack([put(Z),put(Z)])
                    for key in ['F','G']:v['d'+key]=np.zeros(v[key].shape)
                    calc=integrate(so,v,1)
                    w=[np.zeros(3) for i in range(3)]
                    for n in range(0,14):
                        for sy in [-1,1]:
                            q=(1+sy/np.sqrt(3))/2
                            def b(f,l):return f[l+9] if l<=13 else 0
                            def inter(f):return (1-q)*b(f,n)+q*b(f,n+1)
                            g=inter(F).conj()*inter(G)*float(pt(C*h))/2
                            d=np.array([*g,g[1]-g[0]])
                            w[0]+=d.real;w[1]+=d.real*(float(pt(h))*(N+n+q)-float(pt(c)));w[2]+=2*d.imag
                    z=max(max(abs(calc[label][:,0]-y)) for label,y in zip(['E','M','Q'],w))
                    assert z<5e-6,(z,N,idx)
                    cases[str(N)+'/'+str(nn)+'/'+str(idx)]=float(z)
    save(root/'ARMONICOS.json',dict(n=len(cases),todos_pasan=True,
        maximo_sin_normalizar=max(cases.values()),casos=cases,
        notas='Amplitud sintética de orden uno. −4 antes del corte, −1 muestra previa, 0 corte, +1 y +7 después. 99 combina 23 índices.'))
if __name__=='__main__':main()
