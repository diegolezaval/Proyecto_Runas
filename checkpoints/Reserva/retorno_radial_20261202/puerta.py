"""Puerta algebraica reproducible de la prueba de retorno; no integra M2."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = HERE.parent / "mision_paquete_negativo_20261125"
sys.path.insert(0, str(ROOT / "herramientas"))
from modelo_m2 import BENCHMARK as model


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(R, h, case, hashes):
    path = f"datos/estados_iniciales/R{R}_h{h}_{case}.npz"
    p = OLD / path
    assert sha(p) == hashes[path]
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
    with np.load(p, allow_pickle=False) as z:
        assert (z["tau"], z["R"], z["dx"]) == (300, R, h)
        arr = np.stack([z["q"], z["v"]])
    assert arr.shape == (2, 3, round(R / h)) and arr.dtype == np.float64
    assert np.isfinite(arr).all()
    return arr, hashes[path]


def geometry(n, h):
    e = np.arange(n+1)*h
    return (e[1:]+e[:-1])/2, np.diff(e**3)/3, e[1:-1]**2/h


def pieces(state, w, c, quadratic):
    (a, b, z), (va, vb, vz) = state
    p = (model.mass2*(a*a+b*b) + .5*model.mediator**2*z*z
         if quadratic else model.potential(np.hypot(a,b), z))
    bulk = 4*np.pi*w*(va*va+vb*vb+.5*vz*vz+p)
    face = 4*np.pi*c*(np.diff(a)**2+np.diff(b)**2+.5*np.diff(z)**2)
    charge = 8*np.pi*w*(a*vb-b*va)
    return bulk, face, charge


def totals(state, w, c, select, quadratic=False):
    bulk, face, charge = pieces(state, w, c, quadratic)
    inner_faces = select[:-1] & select[1:]
    return np.array([bulk[select].sum() + face[inner_faces].sum(), charge[select].sum()])


def increment(base, pulse, w, c, select):
    # Difference density first; avoids subtracting two extensive totals.
    x = pieces(base+pulse, w, c, False)
    y = pieces(base, w, c, False)
    inner = select[:-1] & select[1:]
    return np.array([np.sum((x[0]-y[0])[select])+np.sum((x[1]-y[1])[inner]),
                     np.sum((x[2]-y[2])[select])])


def flux(state, c, select, h):
    q,v = state
    a,b,_ = q
    f = -4*np.pi*c*np.sum(np.array([1,1,.5])[:, None]*(v[:,1:]+v[:,:-1])*np.diff(q),axis=0)
    j = -8*np.pi*c*(a[:-1]*b[1:]-b[:-1]*a[1:])
    inner = select[:-1] & select[1:]
    def stats(x):
        x=x[inner]
        return [float(h*x.sum()), float(h*np.maximum(x,0).sum()), float(h*np.minimum(x,0).sum())]
    return [stats(f),stats(j)]


def ramp(r, l, u):
    t = np.clip((r-l)/(u-l),0,1)
    return .5-.5*np.cos(np.pi*t)


def reverse(state):
    return state * np.array([[1,-1,1],[-1,1,-1]])[:,:,None]


def main():
    hashes = {p:s for s,p in (line.split(maxsplit=1) for line in (OLD/"SHA256SUMS").read_text().splitlines())}
    ans = {"protocolo_sha256":sha(HERE/"PROTOCOLO.md"),"fuente":"c406dd0a8ff9cdc579e0f247dc96c35ac935ed18",
           "integraciones":0,"columnas":["E", "Q"],
           "columnas_flujo_instantaneo_integrado_en_r":["neto","positivo","negativo"],"cajas":{}}
    boxes={}
    for R,h in [(512,.025),(576,.025),(512,.05)]:
        loaded,sl = read(R,h,"cargada",hashes)
        twin,st = read(R,h,"gemela",hashes)
        d = loaded-twin
        boxes[R,h] = (loaded,twin,d)
        r,w,c=geometry(d.shape[-1],h)
        ext=r>60
        uncut=reverse(d)
        base_ref=totals(uncut,w,c,ext)
        row={"NPZ_sha256":{"cargada":sl,"gemela":st},"dimensiones":list(d.shape),
             "primer_retorno_pared_en_r360_tau":2*R-144-360,
             "primer_retorno_pared_en_r60_s":2*R-144-60-300,
             "exterior_no_recortado":base_ref.tolist(),
             "diferencia_cuadratica_r60_80":totals(d,w,c,(r>60)&(r<80),True).tolist(),
             "diferencia_cuadratica_r140_180":totals(d,w,c,(r>140)&(r<180),True).tolist(),
             "diferencia_cuadratica_r350_360":totals(d,w,c,(r>350)&(r<360),True).tolist(),
             "diferencia_cuadratica_r_mayor_360":totals(d,w,c,r>360,True).tolist(),"recortes":{}}
        core = r<40
        phase_core = np.angle(w[core]@(loaded[0,0,core]+1j*loaded[0,1,core]))
        row["fase_nucleo_cargada_rad"] = float(phase_core)
        for b in (61,62,64):
            m=ramp(r,60,b)*(1-ramp(r,350,360))
            outgoing=d*m
            incoming=reverse(outgoing)
            vac=totals(incoming,w,c,ext)
            lhs, rhs = np.array(flux(outgoing,c,ext,h)), np.array(flux(incoming,c,ext,h))
            np.testing.assert_array_equal(lhs[:,0],-rhs[:,0])
            np.testing.assert_array_equal(totals(outgoing,w,c,ext),vac)
            vl=increment(loaded,incoming,w,c,ext)
            vt=increment(twin,incoming,w,c,ext)
            # Official interior uses half the face energy at r60. Fields and
            # velocities in the interior cells themselves are unchanged.
            ix = round(60/h)-1
            def half_face_delta(base):
                x = pieces(base+incoming,w,c,False)[1][ix]
                y = pieces(base,w,c,False)[1][ix]
                return float((x-y)/2)
            phase_pulse = np.angle(complex(*incoming[0,:2,np.argmax(np.hypot(*incoming[0,:2])*r)]))
            phase_relative = float(np.angle(np.exp(1j*(phase_pulse-phase_core))))
            row["recortes"][str(b)]={"fase_pulso_menos_nucleo_rad":phase_relative,
              "incremento_compartido_E_cara_r60_mitad":{name:half_face_delta(base) for name,base in
                  (("cargada",loaded),("gemela",twin),("vacio",np.zeros_like(d)))},"vacio":vac.tolist(),"delta_vacio_respecto_exterior":(vac-base_ref).tolist(),
              "incremento_cargada":vl.tolist(),"incremento_gemela":vt.tolist(),
              "interaccion_cargada":(vl-vac).tolist(),"interaccion_gemela":(vt-vac).tolist(),
              "diferencia_inyeccion_cargada_gemela":(vl-vt).tolist(),
              "norma_cuadratica_omitida_exterior":totals(uncut-incoming,w,c,ext,True).tolist(),
              "norma_cuadratica_omitida_interior_60_80":totals(uncut-incoming,w,c,(r>60)&(r<80),True).tolist(),
              "flujo_original":lhs.tolist(),"flujo_revertido":rhs.tolist()}
        ans["cajas"][f"R{R}_h{h}"]=row
    n=round(360/.025)
    ans["comparacion_cajas_max_abs_h0.025_r_menor_360"] = {
        k:np.max(abs(a[:,:,:n]-b[:,:,:n]),axis=-1).tolist() for k,a,b in
        zip(("cargada","gemela","diferencia"),boxes[512,.025],boxes[576,.025])}
    main=ans["cajas"]["R512_h0.025"]["recortes"]
    ans["sensibilidad_corte_61_64_vacio_abs"] = abs(np.array(main["61"]["vacio"])-main["64"]["vacio"]).tolist()
    ans["sensibilidad_corte_61_64_interaccion_diferencial_abs"] = abs(np.array(main["61"]["diferencia_inyeccion_cargada_gemela"])-main["64"]["diferencia_inyeccion_cargada_gemela"]).tolist()
    ans["cambio_malla_pulso_principal_abs"] = abs(np.array(main["62"]["vacio"])-ans["cajas"]["R512_h0.05"]["recortes"]["62"]["vacio"]).tolist()
    ans["reserva_recorte_3U"]=[4.160359275e-8,4.619064475e-8]
    reserve = np.array(ans["reserva_recorte_3U"])
    ans["corte_principal_supera_reserva"] = (abs(np.array(main["62"]["delta_vacio_respecto_exterior"])) > reserve).tolist()
    ans["razon_sensibilidad_61_64_a_reserva"] = (np.array(ans["sensibilidad_corte_61_64_vacio_abs"])/reserve).tolist()
    if not all(ans["corte_principal_supera_reserva"]):
        raise RuntimeError("La puerta debe reevaluarse si cambian los datos; este script no autoriza integrar.")
    ans["dictamen"]="detenido antes de integrar: no se acredita el efecto del recorte al nivel de decisión"
    return ans


if __name__ == "__main__":
    print(json.dumps(main(),indent=2,ensure_ascii=False,allow_nan=False))
