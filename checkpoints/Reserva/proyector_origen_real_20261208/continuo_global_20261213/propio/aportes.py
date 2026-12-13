"""Influencia de dos términos algebraicos de la fuerza en el salto del continuo."""
from integral import *
def measure(d,lib,m,rank,eta):
    name='Phi' if m==1 else 'chi'
    pp=np.load(d/'p.npy')
    N=900000;g=build_grid(pp,m);ALL=np.ones(len(g['mask']),bool)
    obs=[];spec={}
    for key in ('','_F'):
        v=np.load(d/(name+key+'.npy'))
        p=pp.ravel()
        pick=int(np.argmin(abs(p-eps0)))
        spec['p']=float(p[pick])
        obs.append(v[pick,1,:,0].copy())
        G,a,der,part=prepare(pp,v,g,N,1)
        del part,v
        K,D=apply(lib,g,rank,eta,G,ALL,ALL,a)
        tot=total(G,der,a,g,K,D,N)[0]
        if not key:
            free=tot
            G0,der0,K0_,D0=G,der,K,D
        else:
            boundary=tot
    cross=total(G0+G,der0+der,a,g,K0_+K,D0+D,N)[0]-free-boundary
    full=free+boundary+cross
    spec.update(R_libre=decimal(abs(obs[0])),R_frontera=decimal(abs(obs[1])),R_conjunto=decimal(abs(sum(obs))),
                razon=decimal(abs(sum(obs))/abs(obs[0])))
    print(name,'libre, frontera, interferencia y conjunto',*[float(x[2,2]) for x in (free,boundary,cross,full)],flush=True)
    return dict(libre=free,frontera=boundary,cruces=cross,juntos=full,incremento=boundary+cross),spec
def main():
    d=Path(sys.argv[1]);out=Path(sys.argv[2])
    rank,eta=int(sys.argv[3]),float(sys.argv[4])
    ref=data(sys.argv[5])
    with tempfile.TemporaryDirectory() as tmp:
        lib=compile_tree(tmp)
        vals={};sample={}
        for m in [100,1]:
            name='Phi' if m==1 else 'chi'
            vals[name],sample[name]=measure(d,lib,m,rank,eta)
            assert decimal(vals[name]['libre'])==ref['datos'][name]['total']
        vals['suma']={k:vals['Phi'][k]+vals['chi'][k] for k in vals['chi']}
        save(out,dict(orden_filas=['E','Q','M'],orden_columnas=tags+['adelantada-original'],
             caracter='Diagnóstico. Salto de continuo únicamente. Las diferencias restantes, términos fuera de banda y sus cruces siguen pendientes.',
             amplitud_hoja_positiva=sample,
             datos={f:{k:decimal(z) for k,z in q.items()} for f,q in vals.items()}))
if __name__=='__main__':main()
