"""Reproduce exclusivamente los intervalos históricos 600..900 de vacío abierto.
El registro auxiliar no alimenta el paso. Los estados y trazas quedan locales."""
import sys,json,hashlib,subprocess,ctypes as ct,tempfile
from pathlib import Path
import numpy as np
R,D,W,O=map(lambda x:Path(x).resolve(),sys.argv[1:])
B=R/'checkpoints/Reserva/proyector_origen_real_20261208'
sys.path[:0]=[str(B),str(B.parent/'proyector_espacial_20261207'),str(B.parent/'calibracion_ciega_lector_20261207')]
import par
def read(p):return json.loads(p.read_text())
def huella(v):return hashlib.sha256(v.tobytes(order='C')).hexdigest()
def tercero(J):
    ld=np.longdouble
    f=read(B/'tercer_modo_fisico_20261210/RESULTADO.json')
    def avg(a):return (ld(a[0])+ld(a[1]))/2
    delta=avg(f['delta_lambda']);norm=avg(f['norma'])
    j=np.arange(J,dtype=ld)
    w=(3*j*j+3*j+1)/192000
    x=ld(1);u=ld(0);col=np.zeros(J,ld)
    for k in range(J):
        col[k]=x
        u+=(delta*w[k]-ld(1)/60)*x
        x+=40*u/((k+1)**2)
    col[1::2]*=-1
    assert abs(col[2399]/norm-avg(f['caras_fisicas_por_unidad_de_proyeccion'][0]))<1e-10
    return col*w/norm
def grabador(tmp):
    s=(B/'crecer.c').read_text()
    # Usamos wg sólo como vector de proyección 3, eliminamos salidas prescindibles.
    a=s.index('   double rho=',s.index('static void record'))
    b=s.index('   o[6]',a)
    c=s.index('   if(i>2400)',b)
    d=s.index('\n }\n}',c)
    z=s[:a]+s[b:c]+'''   o[24]+=wg[j]*a0; o[25]+=wg[j]*b0; o[26]+=wg[j]*z0;'''+s[d:]
    assert z[z.index('int avanzar'):]==s[s.index('int avanzar'):]
    path=Path(tmp)/'c.c';path.write_text(z)
    out=path.with_suffix('.so')
    subprocess.run(['cc','-O3','-march=native','-ffp-contract=off','-shared','-fPIC',path,'-o',out],check=True)
    lib=ct.CDLL(str(out))
    A=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    I=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    lib.avanzar.argtypes=[ct.c_int]*4+[I,ct.c_double]+[A]*14+[ct.c_int]*2
    lib.avanzar.restype=ct.c_int
    lib.toma.argtypes=[ct.c_int]*3+[I]+[A]*11+[ct.c_int]
    lib.toma.restype=None
    return lib,hashlib.sha256(z.encode()).hexdigest()
ref=read(B/'separacion_ligado_real/correccion_fuerza/FUERZAS.json')
fuente=read(B/'residuos_abiertos_20261208/RESULTADO.json')['huellas_input']
def ejecutar(lib,tag):
    src=D/tag;dst=W/tag;dst.mkdir(parents=True,exist_ok=True)
    for fn in ['tau600.npz','cara_r60.npy','proyeccion_aux.npy']:
        assert par.hashfile(src/fn)==fuente[tag+'/'+fn]
    n=read(src/'COMPLETO.json')['celdas']
    q,v,acc=np.zeros((3,3,n+2))
    with np.load(src/'tau600.npz') as z:
        assert z['tau']==600
        top=int(z['top']);q[:,:top+1]=z['q'];v[:,:top+1]=z['v']
    lo,hi,*wi=par.weights(n,True)
    coeff=tercero(85000)
    wi[1]=np.zeros(n);wi[1][:len(coeff)]=coeff
    ip=par.points(None)[6:8].copy()
    th=np.array(ref['acoplamientos_malla'])
    rec=np.empty((1000,2,6));diag=np.empty((1000,30))
    Y=np.empty((300001,2,3));A=np.empty((300001,6));P=np.empty((300001,3))
    lib.toma(n,top,2,ip,th,q,v,*wi,rec[0],diag[0],1)
    Y[0]=rec[0,:,:3];A[0]=diag[0,6:12];P[0]=diag[0,24:27]
    assert np.array_equal(np.load(src/'cara_r60.npy',mmap_mode='r')[-1],Y[0])
    assert np.array_equal(np.load(src/'proyeccion_aux.npy',mmap_mode='r')[-1],A[0])
    checks={}
    for i in range(301):
        if i:
            top=lib.avanzar(n,top,1000,2,ip,.001,lo,hi,th,q,v,acc,*wi,rec,diag,1,0)
            assert top<len(coeff)
            s=slice(1000*(i-1)+1,1000*i+1)
            Y[s]=rec[:,:,:3];A[s]=diag[:,6:12];P[s]=diag[:,24:27]
        if i%25==0:print(tag,600+i,top,flush=True)
        if i%100:continue
        tau=str(600+i);entry=ref[tag]['retomas'][tau]
        row=dict(top=top)
        for key,x in [('sha256_q',q),('sha256_v',v)]:
            row[key]=huella(x[:,:top+1])
            assert row[key]==entry[key],(tag,tau,key,row[key],entry[key])
        row['max_error_registro_3']=float(np.max(abs(P[i*1000]-q[:,1:top+1]@coeff[:top])))
        checks[tau]=row
        if i:
            np.savez(dst/('tau'+tau+'.npz'),q=q[:,:top+1],v=v[:,:top+1],top=top,tau=i+600)
        print(tag,tau,'q y v verificados',flush=True)
    V=np.stack([v[:,1:top+1]@w[:top] for w in wi[2:4]])
    V3=v[:,1:top+1]@coeff[:top]
    assert np.array_equal(Y[-1],q[:,2400:2402].T)
    np.savez(dst/'historia.npz',caras=Y,aux=A,p3=P,aux_v=V,v3=V3)
    return dict(cortes=checks,celdas=n,pasos=300000,caras=huella(Y),aux=huella(A),p3=huella(P))
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        lib,digest=grabador(tmp)
        z=dict(sha256_C_con_registro=digest,trabajadores=1)
        for tag in ['original','adelantada']:z[tag]=ejecutar(lib,tag)
        par.atomic_json(O,z)
