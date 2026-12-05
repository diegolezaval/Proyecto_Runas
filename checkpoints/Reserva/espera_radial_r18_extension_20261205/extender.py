"""Una espera sin fuente desde tau300 a 497, R512, ramas en serie."""
import sys,json,time
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
import numpy as np
from numpy.lib.format import open_memmap
from base import BR, sha, unpack, FORMA_SHA
root,old,form,hist,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
p=root/'checkpoints/Reserva/mision_paquete_negativo_20261125'
sys.path.insert(0,str(p))
import simular as ref
g=ref.rejillas()[512,.025]
assert sha(form)==FORMA_SHA
r,w,hf,hz,fc,zc,fg,zg=np.load(form,allow_pickle=False)
assert np.array_equal(r,g.r[:g.port+1]) and np.array_equal(w,g.w[:g.port+1])
h={path:s for s,path in (line.split(maxsplit=1) for line in (p/'SHA256SUMS').read_text().splitlines())}
oldmeta=json.loads((old/'ADQUISICION.json').read_text())
in_old=ref.previo.entradas()[3]
operator=ref.ANTERIOR/'senal.c'
def checked(rel):
    assert sha(p/rel)==h[rel],rel
    return p/rel
def maxshape(a,b):return np.max(abs(a-b),axis=-1).tolist()
def source(name,tag,eq,Z):
    rel=f'datos/estados_iniciales/R512_h0.025_{name}.npz'
    q,v=ref.leer_estado(checked(rel),g)
    P0=np.stack([q[:,1:g.port+2],v[:,1:g.port+2]])
    previous=old/(tag+'.npy')
    assert sha(previous)==oldmeta['ramas'][tag]['sha256']
    P1=np.load(previous,mmap_mode='r',allow_pickle=False)[-1]
    end=np.load(BytesIO(Z.read(name+'.npy')),allow_pickle=False)[-1]
    err=np.array(maxshape(P0,P1)); err60=np.array(maxshape(P0[:,:,-2:],end))
    lim=np.array([3e-12,2.1e-10])[:,None]
    assert np.all(err<=lim) and np.all(err60<=lim),(name,err,err60)
    proj=unpack(np.stack([P0,P1]),r,w,hf,hz,*eq)
    dp=[np.abs(u[0]-u[1]).tolist() for u in proj[2:4]]
    assert max(dp[0])<=3e-12 and max(dp[1])<=2.1e-10,(name,dp)
    return (q,v),dict(fuente_sha=h[rel],max_campo_vel_R256=err.tolist(),max_campo_vel_r60_R512=err60.tolist(),
      abs_delta_proy_phi_chi_y_derivadas=dp,delta_fase_circular=float(np.angle(np.exp(1j*(proj[4][0]-proj[4][1])))),
      delta_fase_punto=float(proj[5][0]-proj[5][1]))
scan={}
with ZipFile(hist) as z:
    for i,(_,name,tag) in enumerate(BR):
        scan[name]=source(name,tag,[(fc,zc),(fg,zg)][i],z)
out.mkdir(exist_ok=False,parents=True)
(out/'EMPALME.json').write_text(json.dumps({n:x[1] for n,x in scan.items()},sort_keys=True,indent=2)+'\n')
print('Empalmes verificados; comienzan las dos extensiones en serie',flush=True)
chs=['E40','Q40','E60','Q60','FE40','FQ40','FE60','FQ60']
res={}
with TemporaryDirectory() as tmp:
    lib=ref.previo.compilar(tmp)
    for _,name,tag in BR:
        tick=time.perf_counter()
        (q,v),splice=scan[name]
        F=np.zeros(6); profile=np.ones(g.n)
        rr=f'datos/principal/{name}_sin/'
        rs=np.genfromtxt(checked(rr+'serie.csv'),delimiter=',',names=True)[:198]
        ss=np.genfromtxt(checked(rr+'sondas.csv'),delimiter=',',names=True)[:789]
        assert np.array_equal(rs['s'],np.arange(198)) and np.array_equal(ss['s'],np.arange(789)*.25)
        S=np.column_stack([ss[k] for k in ss.dtype.names[1:]])
        R=np.column_stack([rs[k] for k in chs])
        target=out/(name+'.npy'); y=open_memmap(target,mode='w+',dtype='<f8',shape=(3941,2,3,g.port+1))
        meas=[]; probes=[]
        for k in range(3941):
            if k: ref.previo.avanzar_libre(lib,g,q,v,.0005,100,F)
            y[k,0]=q[:,1:g.port+2]; y[k,1]=v[:,1:g.port+2]
            if k%5==0:probes.append(ref.observar_sonda(q,g))
            if k%20==0:meas.append([*ref.previo.inventario(g,q,v,profile)[2:],*F[[0,1,3,4]]])
        y.flush();del y
        a=np.asarray(meas)
        dr=a-R; ds=np.asarray(probes)-S
        assert np.isfinite(a).all() and np.isfinite(ds).all()
        np.savetxt(out/(name+'_balance.csv'),np.c_[np.arange(len(a)),a],header='s,'+','.join(chs),comments='',delimiter=',',fmt='%.17g')
        b=a[:,:4]-a[0,:4]+a[:,4:]
        res[name]=dict(pasos=394000,empalme=splice,sha256_traza=sha(target),bytes=target.stat().st_size,
          archivo=target.name,columnas_inventario_flujo=chs,segundos=time.perf_counter()-tick,
          cotejo_sin_onda=dict(filas_flujo=len(a),filas_sondas=len(ds),max_abs=np.max(abs(dr),axis=0).tolist(),
            final_delta=dr[-1].tolist(),final_a=a[-1].tolist(),max_sondas_Phi=np.max(abs(ds),axis=0).tolist(),
            cierre_max_E40_Q40_E60_Q60=np.max(abs(b),axis=0).tolist(),
            serie_sha=h[rr+'serie.csv'],sondas_sha=h[rr+'sondas.csv']))
        print(name,'tau497',res[name]['cotejo_sin_onda']['max_abs'],flush=True)
(out/'ADQUISICION.json').write_text(json.dumps(dict(caja=512,h=.025,dt=.0005,cadencia=.05,filas=3941,
  forma_sha=FORMA_SHA,traza_historica_sha=sha(hist),operador_sha=sha(operator),entradas_previas=in_old,ramas=res),
 sort_keys=True,indent=2,allow_nan=False)+'\n')
