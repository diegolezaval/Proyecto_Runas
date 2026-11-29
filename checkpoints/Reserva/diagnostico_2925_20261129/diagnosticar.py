"""Read-only ledger for the first rejected interval after installing E1/E7."""
import json,sys
from pathlib import Path
from types import SimpleNamespace
from importlib.util import spec_from_file_location,module_from_spec
import numpy as np

HERE=Path(__file__).resolve().parent
PRE=HERE.parent/"e1_e7_causal_20261129"
f=PRE/"marchar.py"
sp=spec_from_file_location("causal_29125",f)
m=module_from_spec(sp);sp.loader.exec_module(m)
ref,q,d,audit=m.ref,m.q,m.d,m.audit
NAMES=("prescrita","resto","Sx","defecto_posicion","defecto_velocidad")


def study(step,march,table):
    ar=m.scan.packet(PRE)["causal"]
    rows=ar["filas"]; n=len(rows)
    assert n==234 and rows[-1]["t"]==29.25 and not rows[-1]["aceptado"]
    baseline=json.loads(ref.packet("marcha"))["actual"]["marcha"]["ensayo"]["resultado"]
    prepare={"prefijo":ar["prefijo"],"ultima":rows[-1]}
    collect,local,env,result={},{},{},{}
    old_adv=d.Comparison.advance
    def adv(self,best,J,row,adj,linear,remainder,jump,op_extra,shift_cap=None,feedback_cap=None):
        old_adv(self,best,J,row,adj,linear,remainder,jump,op_extra,
                shift_cap=shift_cap,feedback_cap=feedback_cap)
        a=self.rows[-1]
        p=np.sqrt(self.op**2+op_extra)*row["pos"]
        v=row["vel"]
        z=np.stack([np.linalg.norm(self.shapes*best,axis=1),a["fuerza_resto"],a["cota_Sx"],
                    np.full(5,p),np.full(5,v)],axis=1)
        collect[len(self.rows)-1]=(z.copy(),jump)
        env["baseE"]=self.E
    ref_line=next(i for i,s in enumerate(f.read_text().splitlines(),1) if "out.append(F+fb+sx" in s)
    def watch(frame,event,value):
        v=frame.f_locals
        if event=="line" and frame.f_lineno==ref_line:
            mem=v["mem"]
            comp=[v["F"],v["fb"],v["sx"],mem["pos"],mem["vel"]]
            local.setdefault(v["j"],{})[len(v["out"])]=comp
        if event=="return" and value is not None:
            env["models"]=v["models"]
            env["W"]=v["W"]
            env["bank"]=v["bank"]
        return watch
    def trace(frame,event,value):
        if event=="call" and frame.f_code.co_name=="point" and frame.f_code.co_filename==str(f):
            return watch
        return None
    def relay(a,b,c,_):
        previous=sys.gettrace()
        sys.settrace(trace)
        try:actual,states,_,_=m.run(a,b,c,baseline,"causal","bloques")
        finally:sys.settrace(previous)
        assert actual["prefijo"]==ar["prefijo"]
        assert json.loads(json.dumps(list(states.values()),allow_nan=False))==rows
        return prepare
    def assemble(log,raw,kernels,banks,coef):
        assert set(collect)==set(local)==set(range(n))
        raw_all=np.stack([collect[j][0] for j in range(n)])
        hops=np.array([collect[j][1] for j in range(n)])
        np.testing.assert_array_equal(hops,[z["salto"] for z in rows])
        np.testing.assert_array_equal(hops,[z["salto"] for z in raw])
        local_all=np.asarray([[local[j][k] for k in (0,1)] for j in range(n)])
        jump=np.r_[np.cumprod(hops[:0:-1])[::-1],1.]
        comp=raw_all*env["baseE"][:n][::-1,:,None]*jump[:,None,None]
        own=np.stack([local_all[:,k,:]*M["ker"][:n][::-1,None]*jump[:,None]*q.pad
                      for k,M in enumerate(env["models"])],axis=1)
        end=rows[-1]
        x,e=np.array(end["X"]),np.array(end["E"])
        audit.same(comp.sum(axis=(0,2)),e)
        audit.same(own.sum(axis=(0,2)),[end["E6"],end["E7"]])
        audit.same(log[-1]["punto"],end["punto"][0])
        re=np.column_stack([comp[:,1],comp[:,4],own[:,0],own[:,1]]).reshape(n,4,5)
        # column_stack concatenates the four groups of five source columns.
        audit.same(re[:,0].sum(),e[1])
        audit.same(re[:,1].sum(),e[4])
        ep=np.array([e[4],end["E6"],end["E7"],x[4],e[3]])
        def outside(v):
            e0=e.copy(); x0=x.copy(); e0[4],x0[4],e0[3]=[v[k] for k in (0,3,4)]
            a=[q.q.boxes.env(env["bank"],4,x0,e0)]
            for k,M in enumerate(env["models"]):
                z=np.sqrt(np.longdouble(v[0])**2+M["b"]*np.longdouble(v[4])**2+M["a"]*np.longdouble(v[k+1])**2)
                a.append(M["cf"]*(float(z)*q.pad))
            v0=np.min(a,axis=0); i=int(np.argmax(v0))
            return dict(cota=float(v0[i]),radio=float(d.g.r[q.sl][i]),forma=["original","E6","E7"][np.argmin(np.asarray(a)[:,i])],
                        cotas=[float(a0[i]) for a0 in a],fuera=int(np.count_nonzero(v0>d.tube)))
        control=outside(ep)
        assert control["cota"]==end["punto"][4]
        np.testing.assert_array_equal(end["entrada"],rows[-2]["punto"])
        faces=np.array([a["caras"] for a in log]); gamma=np.array([a["gamma"] for a in log])
        E1=np.array([a["E1"] for a in raw])
        I,Z=np.array([a["trabajo"] for a in log]).T
        F=np.array([a["F"] for a in log]); R=np.array([a["no_lineal"] for a in log])
        tail=log[-1]; ca,cq,cb=coef
        def work(v):
            p=audit.pad
            return np.minimum(F+R+v,p*(F+p*np.hypot(I,Z+v)))
        val0=work(faces)
        def inside(v):
            D=np.cumsum(d.h*(val0-work(v))); ph=0.
            for a,b in zip(log,D):
                c,_,s=a["coef_fase"]
                ph=0. if a["rama_beta"]=="volumen" else s*(ph+d.h*c*b)
            return float(audit.pad*np.max(ca*(tail["D"]-D[-1])+np.hypot(cq*tail["Q"],cb*(tail["beta"]-ph))))
        audit.same(inside(faces),end["punto"][0])
        isolated={}
        for i,name in enumerate(("E4","E6","E7","X4","E3")):
            def calc(f):
                v=ep.copy();v[i]*=1-f
                return outside(v)["cota"]
            a=ref.required(calc,d.tube)
            isolated[name]=dict(fraccion=a,ahorro=None if a is None else float(a*ep[i]),sin=calc(1))
        wreport={}
        for h in (1,2,8,16,32,55,96,n):
            a0=n-h
            part=re[-h:].sum(axis=0)
            available=part[1:].sum(axis=1)
            ep_cut=ep.copy(); ep_cut[:3]-=available
            disc=np.zeros((n,5))
            for j in range(a0,n):
                jp=np.r_[np.cumprod(hops[j:a0:-1])[::-1],1.]
                disc[j]=(kernels[:j-a0+1,1][::-1]*jp)@raw_all[a0:j+1,1,:]
            audit.same(disc[-1],part[0])
            thresholds={}
            for i,name in enumerate(NAMES):
                def c0(f):
                    return inside(np.minimum(faces,gamma*np.maximum(E1-f*disc[:,i],0)))
                def c4(f):
                    v=ep.copy();v[:3]-=f*part[1:,i]
                    return outside(v)["cota"]
                k0=ref.required(c0,d.tube);k4=ref.required(c4,d.tube)
                thresholds[name]=dict(nucleo=k0,exterior=k4,ambos=(None if k0 is None or k4 is None else max(k0,k4)),
                                      sin=[c0(1),c4(1)])
            def cf(f):
                z=faces.copy();z[-h:]*=1-f
                return inside(z)
            wreport[str(h)]=dict(energias=part.tolist(),sin_nuevas_exterior=outside(ep_cut),
                                 umbral_caras=ref.required(cf,d.tube),umbrales=thresholds)
        rate=np.r_[0.]
        math_old=np.array([rows[-2]["E"][4],rows[-2]["E6"],rows[-2]["E7"]])*hops[-1]
        math_old*=np.exp(np.array([d.geometry()[1][4],.15333237911581862,.15333237911581862])*d.h)
        audit.same(ep[:3]-re[-1,1:,:].sum(axis=1),math_old)
        agot=ep.copy();agot[:3]=math_old
        audit.same(outside(agot)["cota"],wreport["1"]["sin_nuevas_exterior"]["cota"])
        acc=np.array([a["D_dot"] for a in log]).sum(axis=0)*d.h
        audit.same(acc.sum(),tail["D"])
        result.update(fuentes=NAMES,orden_energias=["E1","E4","E6","E7"],
            control_exterior=control,absolutos_aislados=isolated,ventanas=wreport,
            nucleo={"punto":tail["punto"],"radio":tail["r_max"],"D":tail["D"],"Q":tail["Q"],
                    "beta":tail["beta"],"D_acumulado":acc.tolist(),"D_caras_fraccion":float(acc[3]/tail["D"]),
                    "D_orden":["prescrita","realim_interior","realim_transicion","caras","carga","defecto_pos","defecto_vel","eps"]},
            control={"radios":end["radios"],"entrada":end["entrada"],"punto":end["punto"]},
            emisiones=[dict(t=rows[j]["t"],salto=float(hops[j]),E1=raw_all[j,1].tolist(),
                       E4=raw_all[j,4].tolist(),E6=local_all[j,0].tolist(),E7=local_all[j,1].tolist()) for j in range(n)])
        return {"contrastes":{}}
    olds=audit.BASE,audit.N,audit.signed,audit.assemble
    audit.BASE,audit.N,audit.signed,audit.assemble=prepare,n,SimpleNamespace(study=relay),assemble
    d.Comparison.advance=adv
    try:core=audit.study(step,march,table)
    finally:
        audit.BASE,audit.N,audit.signed,audit.assemble=olds
        d.Comparison.advance=old_adv
    return dict(prefijo=ar["prefijo"],rechazo=rows[-1]["t"],filas=n,historial_nucleo=core["core"],**result)


if __name__=="__main__":
    m.cont.main(study,HERE/"resultado.json")
