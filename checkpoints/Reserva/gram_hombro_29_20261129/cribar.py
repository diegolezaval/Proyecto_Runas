"""Cotas independientes a historial fijo; no sustituye retornos de marcha."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import eigh

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "diagnostico_doble_29_20261129"
sys.path.insert(0, str(PRIOR))
import auditar_doble as ref

q, d, cont, audit, runner = ref.q, ref.d, ref.cont, ref.audit, ref.runner
from importlib import import_module
proj = import_module("proyeccion")
CV = ref.old.cv
core = CV.core
cls = CV.audit.current.old.start.fb.sx.Refiner
P = 1 + 2e-10


def gram():
    # Reuse setup's actual sparse inverses and projected RHS, not its spectral surrogate.
    frame_data = {}
    old_profile = sys.getprofile()
    def grab(frame, event, value):
        if event == "return" and frame.f_code is proj.setup.__code__:
            keep = ("T", "a", "ra", "rhs", "pj", "y", "ry", "data")
            frame_data.update({k: frame.f_locals[k] for k in keep})
    sys.setprofile(grab)
    try:
        limits = proj.setup(d, core)[-1]
    finally:
        sys.setprofile(old_profile)
    T, a, ra, rhs, pj, y, ry = [frame_data[k] for k in ("T", "a", "ra", "rhs", "pj", "y", "ry")]
    gcap = max(limits["amplitud"][0]**2, limits["fase"][0]**2)
    mu = gcap * (1 + np.geomspace(.002, 10, 97))
    summary, curves = [], []
    for K, R, residual, solved, s, eigen_cap in (
        (T.T @ a, T, ra, a, T.T @ d.o.kap, limits["amplitud"][0]**2),
        (pj.T @ y, pj, ry, y, rhs.T @ core.u, limits["fase"][0]**2),
    ):
        K = (K + K.T) / 2
        # Upper Loewner shift covers inexact sparse inverse and roundoff.
        delta = np.linalg.norm(R) * np.linalg.norm(residual) / d.o.gap
        delta += 4e-9 * max(1., np.linalg.norm(R)*np.linalg.norm(solved))
        G = K + delta * np.eye(len(K))
        lam, V = eigh(G)
        gap = mu - eigen_cap - 2*delta
        assert np.min(gap) > 0 and np.max(lam) < np.min(mu)
        ss = V.T @ s
        Z = V @ (ss[:, None] / (mu[None, :] - lam[:, None]))
        # Residual checked in original coordinates, no dependence on exact eigvectors.
        Rz = s[:, None] - (mu[None, :] * Z - G @ Z)
        r = np.linalg.norm(Rz, axis=0) + 2e-10*(np.linalg.norm(s)+np.linalg.norm(Z, axis=0))
        lin = np.maximum(0., s @ Z + np.linalg.norm(s)*r/gap) * P
        curves.append(lin)
        summary.append(dict(cota_Loewner=float(delta), margen_min=float(min(gap)),
                            residuo_max=float(max(r)), lambda_max=float(max(lam)),
                            norma_traslacion=float(np.linalg.norm(s))))
    def cap(cr):
        D, Q, B = [cr[k] for k in ("D", "Q", "beta")]
        objective = mu*(D**2 + Q**2*curves[0] + B**2*curves[1])
        i = int(np.argmin(objective))
        return (np.sqrt(objective[i])*P + limits["mezcla"]@np.array([D,Q,B]))*P, float(mu[i])
    return cap, summary


def study(step, march, table):
    receipt = json.loads((PRIOR / "RECUPERACION.json").read_text())
    raw_archive = gzip.decompress(b"".join((PRIOR / f).read_bytes() for f in receipt["partes"]))
    assert hashlib.sha256(raw_archive).hexdigest() == receipt["sha256"]["resultado.json"]
    control = json.loads(raw_archive)
    true_run = json.loads(ref.packet("marcha"))
    base = true_run["actual"]["marcha"]["ensayo"]["resultado"]
    n = len(control["emisiones"])
    cap, certificate = gram()
    native_caps, native_assemble = cls.caps, audit.assemble
    sx, outer, results = {}, {}, {}
    weights, _, known = q.geometry()
    W, r = weights**2, d.g.r
    _, _, ev, _ = d.floor_operator()
    models = []
    for stop in (192., 200., 208.):
        for decay in (.25, .50):
            w = np.exp(-decay*np.maximum.reduce([r[q.sl.start]-r, r-stop, 0*r]))
            edge = d.loc.face[:-1]*np.diff(w)**2/(w[:-1]+w[1:])
            rate = .5*np.sqrt(max((np.r_[edge,0]+np.r_[0,edge])/(d.g.w*w)))*q.pad
            f = np.sqrt(w)
            ratio = f/weights[4]
            models.append((stop, decay, w, f, float(rate),
                           float(max(ratio)*q.pad), float(max(ratio[ev.max(axis=1)>0])*q.pad),
                           np.array([max(f[b]) for b in d.bands])))

    def capture_caps(self, j, radii, current, cr):
        old = native_caps(self, j, radii, current, cr)
        if old is not None:
            val, mu = cap(cr)
            sx[j] = (float(val), mu)
        return old

    def capture_outer(frame, event, value):
        code = frame.f_code
        if event != "return" or code.co_name != "point" or code.co_filename != runner.__file__ or value is None:
            return
        v = frame.f_locals
        work, cur = v["work"], v["cur"]
        x = np.asarray(cur["volumen"])
        F = []
        for _, _, w, f, _, ratio, ratio_sx, masks in models:
            fb = min(cur["fuerza_resto"][4]*ratio, np.linalg.norm(masks*work["rem"]*x)*q.pad)
            if "pair" in work:
                g, L = work["pair"]
                u = np.divide(L*L,g*g,out=np.zeros_like(g),where=g>0)
                bnd, _ = q.ext.dual(W,x*x,w*g*g,u,4)
                fb = min(fb,bnd)
            F.append([np.linalg.norm(f*work["best"])*q.pad, fb, cur["cota_Sx"][4]*ratio_sx, work["pos"], work["vel"]])
        outer[v["j"]] = np.asarray(F)

    def combine(log, raw, kernels, banks, coef):
        full = native_assemble(log, raw, kernels, banks, coef)
        assert set(outer) == set(range(n)) and set(sx) <= set(outer)
        hops = np.array([a["salto"] for a in raw])
        assert np.array_equal(hops, [a["salto"] for a in control["emisiones"]])
        # Certified Sx-only differences using the original per-row accepted emission.
        orig = np.array([a["E1"][2] for a in control["emisiones"]])
        new = np.array([min(orig[j], sx[j][0]) if j in sx else orig[j] for j in range(n)])
        jump = np.r_[np.cumprod(hops[:0:-1])[::-1],1.]
        dif = orig-new
        E1 = np.asarray([a["E1"] for a in raw])
        discounts = np.zeros(n)
        for j in range(n):
            shifts = np.r_[np.cumprod(hops[j:0:-1])[::-1],1.]
            discounts[j] = (kernels[:j+1,1][::-1]*shifts) @ dif[:j+1]
        F = np.array([l["caras"] for l in log])
        gamma = np.array([l["gamma"] for l in log])
        I,Z = np.asarray([l["trabajo"] for l in log]).T
        Fpr = np.array([l["F"] for l in log])
        sep = np.array([l["no_lineal"] for l in log])
        def work(f):
            p = audit.pad
            return np.minimum(Fpr+sep+f,p*(Fpr+p*np.hypot(I,Z+f)))
        ca,cq,cb = coef
        tail = log[-1]
        def inside(de):
            f = np.minimum(F, gamma*np.maximum(E1-de,0.))
            dd = np.cumsum(d.h*(work(F)-work(f)))
            ph = 0.
            for row,z in zip(log,dd):
                c0,_,sigma = row["coef_fase"]
                ph = 0. if row["rama_beta"]=="volumen" else sigma*(ph+d.h*c0*z)
            return float(audit.pad*np.max(ca*(tail["D"]-dd[-1])+np.hypot(cq*tail["Q"],cb*(tail["beta"]-ph))))
        audit.same(inside(np.zeros(n)),base["ultima"]["punto"][0])
        x,e = [np.asarray(base["presupuestos"][-1][name]) for name in ("X","E")]
        shape = true_run["forma"]
        a,b = shape["coef_6"],shape["coef_vecina"]
        weight = next(m[2] for m in known if m[:2]==(shape["tope"],shape["decaimiento"]))
        cc,_ = q.conversion(W[4]+b*W[3]+a*weight,1.,a)
        e6 = true_run["muestras"][str(n-1)]["E6"]
        sm = lambda e6, a, b: float(np.sqrt(np.longdouble(e[4])**2+b*np.longdouble(e[3])**2+a*np.longdouble(e6)**2))*q.pad
        old = np.minimum(ref.old.boxes.env(ref.old.boxes.banks(),4,x,e),cc*sm(e6,a,b))
        assert max(old) == base["ultima"]["punto"][4]
        initial = int(old.argmax())
        all_ = old.copy()
        table_out = []
        outer_history = np.stack([outer[j] for j in range(n)])
        for k,(stop,decay,w,_,rate,*_) in enumerate(models):
            _, ek = d.causal.gains(rate,np.arange(n))
            contributions = (jump*ek[::-1]*q.pad) @ outer_history[:,k,:]
            energy = float(sum(contributions))
            for a in (.25,1.,4.,16.):
                for b in (0.,.25):
                    cc,margin = q.conversion(W[4]+b*W[3]+a*w,1.,a)
                    enabled = np.minimum(old,cc*sm(energy,a,b))
                    all_ = np.minimum(all_,enabled)
                    i = int(enabled.argmax())
                    table_out.append(dict(meseta=stop,decaimiento=decay,coef=a,vecina=b,tasa=rate,
                        energia=energy,fuentes=contributions.tolist(),margen=margin,cota=float(enabled[i]),
                        r=float(r[q.sl][i]),punto_anterior=float(enabled[initial]),fuera=int(np.count_nonzero(enabled>d.tube))))
        i = int(all_.argmax())
        results.update(nucleo=dict(control=float(base["ultima"]["punto"][0]),cota=inside(discounts),certificado=certificate,
                ahorro_E1=float(discounts[-1]),filas_mejoradas=int(np.count_nonzero(dif)),filas_refinadas=len(sx),
                ultimas_32=[float(orig[-32:].sum()),float(new[-32:].sum())],
                emisiones=[[float(orig[j]),float(new[j]),float(discounts[j]),sx.get(j,(None,None))[1]] for j in range(n)]),
            exterior=dict(control=float(old[initial]),cota=float(all_[i]),r=float(r[q.sl][i]),
                fuera=int(np.count_nonzero(all_>d.tube)),candidatos=table_out))
        return full

    # auditar_doble installs its own profile during the replay; chain our
    # observational hook through it while leaving all returned values intact.
    real_setprofile = sys.setprofile
    def setprofile(fn):
        if fn is not None and getattr(fn, "__name__", "") == "profile":
            def chain(frame, event, val):
                fn(frame,event,val)
                capture_outer(frame,event,val)
            real_setprofile(chain)
        else:
            real_setprofile(fn)

    original_profile = sys.getprofile()
    cls.caps, audit.assemble, sys.setprofile = capture_caps, combine, setprofile
    try:
        actual = ref.study(step,march,table)
    finally:
        cls.caps,audit.assemble,sys.setprofile = native_caps,native_assemble,real_setprofile
        real_setprofile(original_profile)
    assert json.loads(json.dumps(actual,allow_nan=False)) == control
    return dict(filas=n,prefijo=base["prefijo"],rechazo=base["ultima"]["t"],
                radios=base["ultima"]["radios"],cierra_ambos=max(results[z]["cota"] for z in results)<=d.tube,**results)


if __name__ == "__main__":
    cont.main(study,HERE/"resultado.json")
