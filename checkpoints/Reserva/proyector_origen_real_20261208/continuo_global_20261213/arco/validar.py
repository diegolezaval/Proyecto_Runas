"""Pruebas cruzadas contra la vía directa, la entrega heredada y el límite de dos cortes."""
from firmado import *
def controlled(path):
    f=read(path)
    return f['por_region']
def main():
    repo,raw,root,out=map(Path,sys.argv[1:5])
    V=repo/'checkpoints/Reserva/proyector_origen_real_20261208/paneles_vecinos_masa_20261213'
    for f in ('anchos','paneles'):
        src=(V/f'propio/{f}.py').read_text()
        assert 'g._faces=g.faces;g.faces=[I(0),I(0)]' in src and "caras=A['caras']" in src
    src=(V/'propio/productos.py').read_text()
    assert 'return x*iv.sqrt(B),(dx+(6*x if window else 0))/iv.sqrt(A)' in src
    # Regresión analítica. Dos arcos, |F|=1, |dφ/dt|=1 en t de −1 a 1.
    assert hi(iv.sqrt(2))<lo(iv.sqrt(4))
    summ={}
    def cmp(name,row,ref,model=0):
        rec=summ.setdefault(name,dict(componentes=0,desvio_maximo=I(0),razon_max=I(0)))
        a=row[3:].reshape(2,2,2,2,2,3)
        for ix,f in enumerate(('Phi','chi')):
            for sy,s in enumerate((-1,1)):
                for t,lab in enumerate(labs):
                    for k,T in enumerate(('R','L')):
                        r0=ref[f'{f}/{s}'][t][T]
                        z=cx(r0)
                        x,y,r=map(float,a[ix,sy,t,model,k])
                        gap=abs(Z(x,y)-center(z));total=I(r)+rad(z)
                        small(gap/total,1)
                        rec['componentes']+=1
                        rec['desvio_maximo']=bigger(rec['desvio_maximo'],gap)
                        rec['razon_max']=bigger(rec['razon_max'],gap/total)
    ref=read(here/'controles/NODOS_masa_64000_64.json')
    assert ref['sha_origen']=='181408a5459a7316285308280842b1460b1b50d19e85b9e7228955310d6a2499'
    Y=np.load(root/'y0.npy'); assert len(Y)==len(ref['filas'])==65
    for j,b in enumerate(ref['filas']):
        cmp('ventana_64',Y[j],b['caras'])
    maxfix=I(0);ne=0
    data=read(V/'RECIBO.json')['huellas_byte_a_byte']
    with tempfile.TemporaryDirectory() as tmp:
        s=Calculator(repo,raw,tmp)
        iv.dps=74;s.patch(I('.0197'),I('.0203'))
        for nombre in ('PANELES','ANCHOS'):
            ref=read(here/f'controles/{nombre}.json')
            assert ref['sha_origen']==data[nombre+'.json'] and len(ref['filas'])==10
            for row in ref['filas']:
                v=s.site(I(row['p']))
                cor={key:[row['corregido'][key+'/'+tag] for tag in labs] for key in row['caras']}
                cmp('veinte_restituidos',v,cor)
                cmp('veinte_antes_de_restituir',v,row['caras'],1)
                for key in cor:
                    for t in range(2):
                        for f in ('R','L'):
                            x0,x1=[cx(z[key][t][f]) for z in (row['caras'],cor)]
                            maxfix=bigger(maxfix,abs(center(x1)-center(x0)))
                            if lo(abs(center(x1)-center(x0)))>hi(rad(x0)+rad(x1)):ne+=1
    print('Revisión de la corrección compartida',ne,snap(maxfix),flush=True)
    pp=read(root/'MALLA.json')['paneles']
    with tempfile.TemporaryDirectory() as tmp:
        iv.dps=138;g=Prueba(repo,raw,tmp)
        for k,r in [(0,1),(1,.5),(2,.5),(5,.5),(10,.5),(12,.5),(17,.5),(21,0)]:
            panel=pp[k];j=int(panel['grado']*r)
            p=I(pt(list(points(panel))[j]))
            x=g.node(p)
            v=np.load(root/f'c{k:02}.npy')[j]
            cmp('directos_nuevos',v,x['caras'])
            print('Prueba completa',k,j,snap(p),flush=True)
    info={k:{m:x if type(x)==int else snap(x) for m,x in v.items()} for k,v in summ.items()}
    orig=read(V/'evidencia/PRODUCTOS_ANCHOS.json')['filas']
    A,B=[controlled(out/f'FIRMADO_{n}.json') for n in (900000,900128)]
    dot={}
    for tramo,label in [('debajo','debajo_vecino'),('encima','encima_vecino')]:
        for f in ('Phi','chi'):
            for ori in ('Y_Z','Z_Y'):
                key=f+'/'+ori
                d=orig[tramo][f]['diagnostico_48'][ori]
                def control(x):return I(x[label]['casos'][key]['M/contraste']['intervalo'])
                v0=control(A);v1=control(B)
                err0=abs(pt(v0)-M(d['abel']['delta']))
                err1=abs(pt(v0-v1)-M(d['hasta_900_128']['delta']))
                dot[tramo+'/'+key]=dict(diferencia_abel=snap(I(err0)),diferencia_128=snap(I(err1)))
                assert err0<M('1e-17') and err1<M('1e-20'),(key,err0,err1)
    fin={}
    for tag in labels:
        key='M/'+tag
        def index(x):return I(x['todo']['total'][key]['intervalo'])
        fin[tag]=box(index(A)-index(B))
    save(out/'CONTROLES.json',dict(referencias=info,anterior=dict(
         componentes_disjuntas=ne,correccion_maxima=snap(maxfix),
         norma_cuadrada_para_unidad_en_dos_arcos=dict(anterior=2,integral=4)),
         comparacion_diagnostico_sin_usar_como_cota=dot,intervalo_M_de_900_a_900_128=fin))
if __name__=='__main__':main()
