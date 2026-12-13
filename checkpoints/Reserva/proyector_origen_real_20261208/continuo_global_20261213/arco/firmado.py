"""Integración del par exterior con separación real. Válida para la cola límite desde un corte entero."""
from calcular import *
@lru_cache(maxsize=None)
def lob(n):
    # Pesos de Clenshaw-Curtis. No se usa una masa puntual para la diagonal temporal.
    assert n%2==0 and n<=2800
    k=np.arange(1,n//2+1)
    z=np.array([float(pt(iv.cos(2*iv.pi*j/n))) for j in range(n)],dtype=np.longdouble)
    a=np.longdouble(2)/(4*k*k-1);a[-1]*=np.longdouble('.5')
    u=np.sum(a*z[(k[None,:]*np.arange(n+1)[:,None])%n],axis=1)
    assert np.finfo(u.dtype).eps<2e-19
    assert (1-u).min()>.99/n**2
    v=2*(1-u)/n;v[0]/=2;v[-1]/=2
    assert abs(v.sum()-2)<2e-15
    return v.astype(float)
def compilar(t):
    o=Path(t)/'pair.so'
    subprocess.run(['gcc','-std=gnu11','-Wall','-O3','-ffp-contract=off','-shared','-fPIC',here/'suma.c','-o',o,'-lquadmath','-lm'],check=True)
    func=ct.CDLL(str(o)).combine
    func.argtypes=[ct.c_int]*4+[ct.c_char_p]+[coeffs()]*5
    func.restype=None
    return func
def cargar(path):
    # Guarda adicional por la aritmética de los factores comunes y el collar.
    v=np.load(path)
    assert v.shape[1]==99 and np.max(v[:,2])<.001 and np.isfinite(v).all()
    a=v[:,3:].reshape(-1,2,2,2,2,2,3)
    a[...,2]+=1.e-16
    return v
def geom():
    # Ambas cotas incluyen el producto de las caras que se están interpolando
    # y el jacobiano de su variable. El otro factor se evalúa en el eje real.
    g=I('8e-11')
    chord=I('.0016')*2*iv.sin(I('.0095'))*iv.sin(I('.0000009')/2)/I('.132')*I('.999')
    big(chord,hi(g))
    M=2*(I(1000)/g+I('.001')/g**2);small(M,'1e18')
    high=I('1e15')*iv.exp(193000*I('1e-5'))/I('.0199')**2
    rem=error(high,2,208)[0]
    small(rem,'1e-40')
    # Cota conjunta de los dos errores de cuadratura por panel, campo, orientación
    # y contraste. Ambos arcos y ambas posibles orientaciones de la resta.
    uy=rem*400*260*I('.043')*M
    uz=I('1.1e-32')*260*I('.043')*M
    r=I(8)*C*h*I('.08')*I('.000036')*I('.043')*(uy*100+uz*I('1e-5'))
    small(r,'1e-19')
    return r
groups=['debajo_resto','debajo_vecino','encima_vecino','encima_resto']
labels=['original','adelantada','contraste']
def classes(x):
    if x=='todo':return groups
    if x=='vecinos':return groups[1:3]
    if x=='resto':return groups[::3]
    return [x]
def main():
    root=Path(sys.argv[1]);dest=Path(sys.argv[2]);n=int(sys.argv[3]) if len(sys.argv)>3 else 900000
    assert 900000<=n<=900128
    t=perf_counter();p=read(root/'MALLA.json')
    a=geom()
    collect=[]
    def wrap(b):return [I(b['l']),I(b['r'])]
    def verify(v,top):
        # Columnas R,L. |U| y |V| se acotan con sus dos caras reales.
        x=v[:,3:].reshape(-1,2,2,2,2,2,3)[:,:,:,:,0,:,:]
        f=abs(x[...,0])+abs(x[...,1])+x[...,2]
        assert max(6*f[:,0].max(),202*f[:,1].max())<top,(f[:,0].max(),f[:,1].max())
    Y=[(k,cargar(root/f'y{j}.npy')) for j,k in enumerate(p['ventana']) if j]
    for k,v in Y:verify(v,1e-5)
    with tempfile.TemporaryDirectory() as tmp:
        f=compilar(tmp)
        for j,z in enumerate(p['paneles']):
            X=cargar(root/f'c{j:02}.npy')
            verify(X,100.)
            val=np.zeros((2,2,3,3,3),dtype=np.longdouble)
            for u,y in Y:
                for idf,m in enumerate((1,100)):
                    r=np.empty((2,3,3,3))
                    f(n,m,u['grado'],z['grado'],payload(wrap(u)+wrap(z)),y,X,lob(u['grado']),lob(z['grado']),r)
                    val[idf]+=r
            collect.append(val)
            print(j,z['lado'],round(perf_counter()-t,2),float(np.sum(val[:,:,2,1,0])),flush=True)
    blocks={}
    for g in [*groups,'vecinos','resto','todo']:
        D=np.sum([row for row,q in zip(collect,p['paneles']) if q['lado'] in classes(g)],axis=0)
        def convert(M0,mult):
            acc={};allv={}
            for ix,typ in enumerate(['E','M','Q']):
                vals={}
                for it,tag in enumerate(labels):
                    b0,r0,c0=map(lambda y:I(str(y)),M0[it,ix,:])
                    rc=I('2e-8')*c0+I('1e-29')
                    rough=a*len(collect)*mult
                    rad1=I('1.0001')*r0+rc+rough
                    vals[tag]=b0+err(rad1)
                    acc[typ+'/'+tag]=dict(centro=box(b0,22),radio_nodos=snap(I('1.0001')*r0),radio_redondeo=snap(rc),radio_cuadratura=snap(rough),intervalo=box(vals[tag],22))
                z=vals['adelantada']-vals['original']-vals['contraste']
                assert lo(z)<=0<=hi(z)
            return acc
        blocks[g]=dict(total=convert(D.sum(axis=(0,1)),4),casos={f'{field}/{ori}':convert(D[ii,jj],1)
                for ii,field in enumerate(('Phi','chi')) for jj,ori in enumerate(('Y_Z','Z_Y'))})
    print('suma',blocks['todo']['total']['M/contraste'],flush=True)
    save(dest/f'FIRMADO_{n}.json',dict(desde_indice=n,por_region=blocks,separado=True,
        alcance='Integral del cruce exterior local desde el corte al infinito. El control uniforme por corte final va en BALANCE.json.'))
if __name__=='__main__':main()
