"""Revisión de archivos; no llama al integrador. Args: ZIP, repo con commit, salida JSON."""
import hashlib, io, json, sys, zipfile
from pathlib import Path
import subprocess
import numpy as np

ZIP, REPO, OUT = map(Path, sys.argv[1:])
REF="037b264c5db2324966daa23e6086bdd684248ddc"
P="checkpoints/Reserva/"
OLD=P+"mision_paquete_negativo_20261125/"
NEW=P+"sensibilidad_recorte_radial_20261203/"
def blob(path):
    return subprocess.check_output(["git","-C",str(REPO),"show",REF+":"+path])
def sha(b):
    return hashlib.sha256(b).hexdigest()
def arsha(a):
    return sha(np.ascontiguousarray(a,dtype="<f8").tobytes())
def traj(b):
    return np.load(io.BytesIO(b),allow_pickle=False)
def pair(a):
    return a.tolist()
def stats(t,a):
    assert np.isfinite(a).all()
    def peak(s,x):
        i=np.argmax(abs(x),axis=0)
        return dict(s=pair(s[i]),firmado=pair(x[i,np.arange(x.shape[1])]))
    sel=lambda l,h:(t>=l)&(t<=h)
    def avg(l,h):
        m=sel(l,h)
        return pair(np.trapezoid(a[m],t[m],axis=0)/(h-l))
    p=sel(260,300)
    return dict(pico=peak(t,a),pico_tardio=peak(t[p],a[p]),
                media=avg(260,300),mitad_1=avg(260,280),mitad_2=avg(280,300),final=pair(a[-1]))
def allstats(t,a):
    return {key:stats(t,x) for key,x in zip(("r40","r60","corona"),(a[:,:2],a[:,2:],a[:,2:]-a[:,:2]))}
def cmap(a, wave):
    return a[:,[7,8,10,11] if wave else [8,9,10,11]]
def closure(a, wave):
    inv=a[:,3:7] if wave else a[:,4:8]
    return cmap(a,wave)+(inv-inv[0])

receipt=json.loads(blob(NEW+"RECUPERACION.json"))
oldmeta=json.loads(blob(OLD+"datos/EJECUCION.json"))
assert sha(ZIP.read_bytes())==receipt["zip"]["sha256"]
assert ZIP.stat().st_size==receipt["zip"]["bytes"]
out=dict(ref=REF,sha256_zip=receipt["zip"]["sha256"],corridas_nuevas=0)
A={}; C={}; finals={}
with zipfile.ZipFile(ZIP) as z:
    assert z.testzip() is None
    manifest={n:h for h,n in map(str.split,z.read("SHA256SUMS").decode().splitlines())}
    assert len(manifest)==50 and len(z.namelist())==51 and set(manifest)==set(z.namelist())-{"SHA256SUMS"}
    for n,h in manifest.items():
        assert sha(z.read(n))==h,(n,h)
    raw=z.read("RESULTADO.json")
    assert sha(raw)==receipt["resultado_sha256"] and raw==blob(NEW+"RESULTADO.json")
    j=json.loads(raw)
    t=np.arange(1201)/4
    for key,v in j["ramas"].items():
        b=z.read(key+".npy"); f=z.read(key+"_s300.npz")
        assert sha(b)==v["sha256_serie"] and sha(f)==v["sha256_npz_final"]
        a=traj(b)
        assert a.shape==(1201,15) and np.array_equal(a[:,0],t)
        with traj(f) as zf:
            assert arsha(zf["q"])==v["sha256_q_final"] and arsha(zf["v"])==v["sha256_v_final"]
            assert np.array_equal(zf["F"],a[-1,7:13])
            R,h,dt=(j["configuraciones"][v["config"]][k] for k in ("R","h","dt"))
            assert tuple(zf[k].item() for k in ("s","R","h","dt"))==(300,R,h,dt)
            finals[key]=zf["q"]
        c=closure(a,True)
        for name,sl in [("r40",slice(0,2)),("r60",slice(2,4))]:
            assert np.array_equal(np.max(abs(c[:,sl]),axis=0),v["cierre_individual_max_"+name])
        A[key],C[key]=a,c
out["archivos_verificados"]=len(manifest)
out["balances_con_onda"]={k:allstats(t,c) for k,c in C.items()}

matches={"principal":"principal","paso":"temporal","caja":"caja576"}
dons=("cargada","gemela")
sources={}
obs={}
for cfg, cfgold in matches.items():
    R,h,dt=(j["configuraciones"][cfg][k] for k in ("R","h","dt"))
    assert [R,h,dt]==oldmeta["mallas"][cfgold][:3]
    old={}
    for case in dons:
        origin=next(o for o in oldmeta["origenes"] if (o["R"],o["h"],o["caso"])==(R,h,case))
        assert origin["sha256"]==j["configuraciones"][cfg]["sha_"+case]
        raw=blob(OLD+"datos/"+cfgold+"/"+case+"_sin/serie.csv")
        old[case]=np.loadtxt(io.BytesIO(raw),delimiter=",",skiprows=1,max_rows=301)
        assert np.array_equal(old[case][:,0],t[::4]) and np.array_equal(old[case][:,1],300+t[::4]) and not old[case][:,12].any()
        sources[cfg+"_"+case]=sha(raw)
    for ramp in (61,62,64):
        fl=[]; cl=[]; inv=[]
        for case in dons:
            w=A[f"{cfg}_{ramp}_{case}"][::4]; n=old[case]
            fl.append(cmap(w,True)-cmap(n,False))
            inv.append((w[:,3:7]-w[0,3:7])-(n[:,4:8]-n[0,4:8]))
            cl.append(closure(w,True)-closure(n,False))
        obs[f"{cfg}_{ramp}"]=dict(flujo_cargada_con_menos_sin_antes_de_descontar_incidente=allstats(t[::4],fl[0]),
                                   flujo_ventaja_corregida=allstats(t[::4],fl[0]-fl[1]),
                                   cambio_inventario_diferencial=allstats(t[::4],inv[0]-inv[1]),
                                   cierre_con_menos_sin_cargada=allstats(t[::4],cl[0]),
                                   cierre_con_menos_sin_gemela=allstats(t[::4],cl[1]),
                                   cierre_ventaja_corregida=allstats(t[::4],cl[0]-cl[1]))
out["controles_sin_onda_sha256"]=sources
out["comparaciones_en_tiempos_enteros"]=obs
cfg="malla"
assert oldmeta["mallas"]["espacial"][:3]!=[j["configuraciones"][cfg][k] for k in ("R","h","dt")]
out["malla_sin_onda_excluida"]="No coincide dt: 0.001 archivado frente a 0.0005 con onda."
def endpoint(q,h,R,dt,th):
    a,b,z=q
    e=np.arange(q.shape[1]+1)*h
    w=np.diff(e**3)/3
    c=e[1:-1]**2/h
    lo=np.r_[0,c]/w; hi=np.r_[c,2*R**2/h]/w
    pad=np.pad(q,((0,0),(1,1)))
    acc=hi*(pad[:,2:]-q)-lo*(q-pad[:,:-2])
    a2=a*a+b*b
    m2,M2,L,G,H=th
    local=m2+2*L*a2+G*z+.5*H*z*z
    acc[0]-=local*a
    acc[1]-=local*b
    acc[2]-=(M2+H*a2)*z+G*a2
    fac=(np.pi*np.array([8,8,4]))[:,None]
    term=np.sum(fac*w*acc**2,axis=0)
    vals=[]
    for radius in (40,60):
        i=round(radius/h)
        # half of the crossing face belongs to the interior inventory
        boundary=np.sum(fac[:,0]*c[i-1]*(q[:,i]-q[:,i-1])*(acc[:,i-1]+acc[:,i]))
        vals.append((dt**2/8)*(np.sum(term[:i])-boundary))
    return np.asarray(vals)

theta=json.loads(blob("datos/theta_comun.json"))["scalar_benchmark"]
p=theta["fundamental_natural_units"]; u=theta["normalization"]
m=u["mass_reference_eV"]; L=u["lambda_reference"]
th=((p["m"]/m)**2,(p["M"]/m)**2,p["lambda0"]/L,p["g"]/(m*np.sqrt(L)),p["h"]/L)
initial={}; out["descomposicion_s300"]={}
for cfg,values in j["configuraciones"].items():
    R,h,dt=(values[k] for k in ("R","h","dt"))
    if (R,h) not in initial:
        st=[]
        for case in dons:
            data=blob(OLD+f"datos/estados_iniciales/R{R}_h{h}_{case}.npz")
            assert sha(data)==values["sha_"+case]
            with traj(data) as s:
                assert (s["tau"],s["R"],s["dx"])==(300,R,h)
                st.append(np.stack([s["q"],s["v"]]))
        initial[R,h]=st
    l,g=initial[R,h]
    e=np.arange(l.shape[-1]+1)*h
    r=(e[1:]+e[:-1])/2
    def ramp(a,b):
        return .5-.5*np.cos(np.pi*np.clip((r-a)/(b-a),0,1))
    for k in (61,62,64):
        w=ramp(60,k)*(1-ramp(350,360))
        pulse=(l-g)*w*np.array([[1,-1,1],[-1,1,-1]])[:,:,None]
        for case,st in zip(dons,(l,g)):
            key=f"{cfg}_{k}_{case}"
            assert arsha(pulse)==j["ramas"][key]["sha256_pulso"]
            p0=endpoint(st[0]+pulse[0],h,R,dt,th)
            p1=endpoint(finals[key],h,R,dt,th)
            cb=p1-p0
            ce=C[key][-1,[0,2]]
            out["descomposicion_s300"][key]=dict(columnas=["r40","r60"],cierre_E=pair(ce),
                     delta_B=pair(cb),resto_E_por_diferencia=pair(ce-cb))
OUT.write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
