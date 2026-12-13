"""Compara el árbol numérico con las sumas sin agrupación de los mismos nodos."""
from integral import *
def run(f):
    test=[]
    gen=np.random.default_rng(13570)
    for n in [1200,4300,8800]:
        x=np.geomspace(1.37e-44,.08,n)
        y=np.geomspace(1.13e-44,.082,n)
        v=gen.normal(size=(n,16))*y[:,None]**.8
        out=np.zeros((n,16))
        f.apply(n,n,32,.25,x,y,v,out)
        rmax=0.;ab=0.
        for i in range(0,n,8):
            u=x[i].astype(np.longdouble)
            z=(1+u*y.astype(ld))/(2*(u-y.astype(ld)))
            s=z@v;w=abs(z)@abs(v)
            rmax=max(rmax,float(np.max(abs(s-out[i])/w)))
            ab=max(ab,float(np.max(abs(s-out[i]))))
        assert rmax<1e-13
        test.append(dict(n=n,fraccion_suma_absoluta=rmax,maximo=ab))
    return test
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        test=run(compile_tree(tmp))
        save(sys.argv[1],test)
