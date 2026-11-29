"""Two new spatial constraints, using the reproduced history but never changing its solver."""
from pathlib import Path
from types import SimpleNamespace
import sys
import json
import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "diagnostico_2925_20261129"))
import diagnosticar as ledger

m, d, q, audit = ledger.m, ledger.d, ledger.q, ledger.audit
projection = m.scan.prior.proj
core = m.scan.prior.core
cls = m.scan.prior.cls
PAD = 1 + 2e-10
WINDOWS = (32, 55, 96)
N = 234
START = N - max(WINDOWS)


def subregions():
    _, signed, eig, _ = d.floor_operator()
    has = np.flatnonzero(np.any(signed != 0, axis=(1, 2)))
    k0 = d.bands[0].start
    k1 = np.searchsorted(d.g.r, 5.)
    k2 = d.bands[1].start
    k4 = has[-1] + 1
    k3 = (k2 + k4) // 2
    ends = [k0, k1, k2, k3, k4]
    regions = [slice(a, b) for a, b in zip(ends, ends[1:])]
    assert np.all(has >= k0) and np.all(has < k4)
    assert all(np.any(eig[s] > 0) for s in regions)
    # For each subregion, retain the original full input resolvent. Two
    # consecutive identical partitions let setup evaluate two supports
    # and their union in one call. We use only the individual caps.
    def proxy(pair):
        return SimpleNamespace(o=d.o, floor_operator=d.floor_operator,
                               geometry=d.geometry, bands=pair)
    certificates = []
    for k in (0, 2):
        certificates.extend(projection.setup(proxy(regions[k:k+2]), core)[:2])
    return regions, certificates


def certified(W,b,c,u,target,exact=False):
    # Coordinate proposals can stall at an intersection. Keep the old
    # search as one proposal, and start from the added rows as well.
    ids=(c>0)&(u>0)
    W,c,u=W[:,ids],c[ids],u[ids]
    if not len(c):
        return 0.,0.
    proposals=[m.ext.dual(W,b,c,u,t) for t in [target,*range(5,len(W))]]
    if exact:
        # Variables are fractions of the cellular ceilings, with separately
        # scaled constraints. Only the resulting nonnegative multipliers
        # are used, never the solver's objective as a certificate.
        C=c*u
        scale=float(np.max(C))
        div=np.maximum(b,1e-300)
        lp=linprog(-C/scale,A_ub=(W*u)/div[:,None],b_ub=np.ones(len(b)),
                   bounds=(0.,1.),method="highs")
        if lp.success:
            lam=np.maximum(0.,-lp.ineqlin.marginals)*(scale/div)
            proposals.append(m.ext.evaluate_dual(W,b,c,u,lam))
    return min(proposals,key=lambda z:z[0])


def check_dual():
    W = np.array([[1., 1.], [1., 0.]])
    c = np.array([4., 1.])
    cap = np.array([1., 1.])
    b = np.array([1., .25])
    optimum = np.sqrt(1.75)
    ans, margin = m.ext.evaluate_dual(W,b,c,cap,np.array([1.,3.]))
    coord, _ = m.ext.dual(W,b,c,cap,0)
    assert optimum <= ans <= optimum*(1+1e-10) and margin >= 0
    assert optimum <= coord <= 2.*(1+1e-10)
    ref, proof = certified(W,b,c,cap,0,True)
    assert optimum <= ref <= ans and proof >= 0
    return dict(optimo=float(optimum), certificado=ans, coordenadas=coord, propuesta_LP=ref)


def study(step, march, table):
    sample = check_dual()
    control = m.scan.packet(ledger.HERE)
    assert control["filas"] == N
    regions, certs = subregions()
    recorded = {}
    outer = {}
    packed = {}
    W = d.geometry()[0]**2
    outer_start = d.bands[4].start
    src0, caps0 = d.sources, cls.caps
    V, _, _, _ = d.floor_operator()
    floor_min = {}

    def sources(*args, **kw):
        for row in src0(*args, **kw):
            j = round(row[2]["t"]/d.h)-1
            if j >= START:
                H = V[outer_start:] + d.blocks(row[3][:, outer_start:])
                val = float(np.linalg.eigvalsh(H)[:, 0].min())
                assert val - 1e-10 > .189
                floor_min[j] = val
            yield row

    def caps(self, j, radii, current, cr):
        ret = caps0(self, j, radii, current, cr)
        if ret is None or j < START:
            return ret
        assert self.gain.shape == (5, core.n)
        gain = self.gain[1].copy()*PAD
        _, signed, _, _ = d.floor_operator()
        mass = np.zeros_like(gain)
        for k, (diag, kap, phase) in enumerate(
                [(self.model.diag, self.model.kr, self.model.ur),
                 (self.model.local, self.model.k1, self.model.u1)]):
            sl = d.bands[k]
            cut = diag*cr["D"] + kap*cr["Q"] + phase*cr["beta"]
            box = np.broadcast_to(radii[k]*self.units, cut.shape).copy()
            wc = core.w[sl, None]
            box = np.minimum(box, np.divide(PAD*cut, wc, out=box.copy(), where=wc>0))
            point = np.linalg.norm(np.einsum("nij,nj->ni", abs(signed[sl]),
                                            box*d.o.sw[sl, None]),axis=1)*PAD
            per_cell = self.shape[1, sl]*point*PAD
            u = np.divide(per_cell, gain[sl], out=np.zeros_like(per_cell), where=gain[sl]>0)
            mass[sl] = (PAD*u)**2
        g2 = gain*gain
        group = np.zeros((len(regions), len(gain)))
        numbers = []
        for i,(region, geom) in enumerate(zip(regions,certs)):
            group[i,region] = g2[region]
            # cap uses its final element as the union; repeating the same
            # local certificate three times makes that union active.
            numbers.append(projection.cap([geom]*3,cr))
        b = np.asarray(current["volumen"])**2
        old_dual, _ = m.ext.dual(W,b,g2,mass,1)
        cap_local, margin = certified(np.vstack([W,group]),
                        np.r_[b,(np.array(numbers)*PAD)**2],g2,mass,1,True)
        assert margin >= 0
        recorded[j] = dict(dual_X=old_dual, dual_regional=cap_local, locales=numbers,
                           DQB=[cr[k] for k in ("D","Q","beta")])
        return ret

    def profile(frame, event, ret):
        if event != "return":
            return
        path = frame.f_code.co_filename
        if path == str(ledger.f) and frame.f_code.co_name == "point" and ret is not None:
            v = frame.f_locals
            j = v["j"]
            if j<START:
                return
            pair = v["mem"]["pair"]
            if pair is None:
                outer[j] = None
                return
            g, loc = pair
            U = np.divide(loc*loc,g*g,out=np.zeros_like(g),where=g>0)
            X = np.array(v["cur"]["volumen"])
            e6, e7 = v["fterms"]
            M = v["models"]
            assert all(np.isfinite([e6,e7])) and j in floor_min
            # These weights only charge exterior cells. The dropped
            # contributions of each comparison energy are nonnegative.
            w6,w7 = (a["w"].copy() for a in M)
            w6[:outer_start] = w7[:outer_start] = 0.
            Wmore = np.vstack([W, w6, w7])
            # Conservative conversion from energy to weighted canonical mass.
            b = np.r_[X**2, PAD*np.array([e6,e7])**2/.189]
            native = v["cur"]["fuerza_resto"][4]
            values=[]
            margins=[]
            for target in [W[4], M[0]["w"], M[1]["w"]]:
                val, cor = certified(Wmore,b,target*g*g,U,4,j in (N-32,N-1))
                assert cor>=0
                values.append(val)
                margins.append(cor)
            outer[j] = dict(dual=values,E6=e6,E7=e7,native=native,margins=margins)
        if path == str(ledger.HERE/"diagnosticar.py") and frame.f_code.co_name == "assemble" and ret is not None:
            packed.update(frame.f_locals)

    before = sys.getprofile()
    cls.caps, d.sources = caps, sources
    sys.setprofile(profile)
    try:
        replay = ledger.study(step, march, table)
    finally:
        sys.setprofile(before)
        cls.caps, d.sources = caps0, src0
    assert json.loads(json.dumps(replay,allow_nan=False)) == control
    assert set(recorded)==set(outer)==set(floor_min)==set(range(START,N)), (len(recorded),len(outer),len(floor_min))
    L, E1, gamma, faces = [packed[k] for k in ("log","E1","gamma","faces")]
    ker = packed["kernels"][:,1]
    ep, outside, inside = [packed[k] for k in ("ep","outside","inside")]
    re, hops = [packed[k] for k in ("re","hops")]
    raw = packed["raw_all"]
    models = packed["env"]["models"]
    re0 = re.copy()
    new_core = raw[:,1,2].copy()
    outer_before = np.column_stack([raw[:,4,1],packed["local_all"][:,:,1]])
    outer_after = outer_before.copy()
    for j in range(START,N):
        new_core[j] = min(new_core[j],recorded[j]["dual_regional"])
        if outer[j] is not None:
            audit.same(outer[j]["native"],outer_before[j,0])
            outer_after[j] = np.minimum(outer_after[j],outer[j]["dual"])
    fall = raw[:,1,2]-new_core
    do = outer_before-outer_after
    discount = np.column_stack([packed["env"]["baseE"][:N,4][::-1],
                               *[M["ker"][:N][::-1]*q.pad for M in models]])
    discount *= packed["jump"][:,None]
    # Verify all three original components against the independently
    # reconciled ledger, before evaluating any candidate differences.
    audit.same(discount*outer_before,re0[:,1:,1])
    scenarios={}
    for width in WINDOWS:
        j0=N-width
        sh=np.zeros(N)
        for j in range(j0,N):
            js=np.r_[np.cumprod(hops[j:j0:-1])[::-1],1.]
            sh[j]=(ker[:j-j0+1][::-1]*js) @ fall[j0:j+1]
        p0 = inside(np.minimum(faces,gamma*np.maximum(E1-sh,0.)))
        ent = ep.copy()
        saving = (discount[j0:]*do[j0:]).sum(axis=0)
        ent[:3] -= saving
        p4 = outside(ent)
        original = re0[j0:,:,1].sum(axis=0)[1:]
        scenarios[str(width)] = dict(nucleo=p0, exterior=p4, recorte_Sx=float(sh[-1]),
                       fraccion_Sx=float(sh[-1]/re0[j0:,0,2].sum()),
                       recortes_E4_E6_E7=saving.tolist(), fracciones_exteriores=(saving/original).tolist(),
                       filas_dual_exterior=sum(outer[j] is not None for j in range(j0,N)),
                       ambos=bool(p0<=d.tube and p4["cota"]<=d.tube))
    return dict(rechazo=replay["rechazo"],prefijo=replay["prefijo"],control=replay["control"],
                control_dual=sample,piso_min=min(floor_min.values()),escenarios=scenarios,
                celdas=[[int(s.start),int(s.stop)] for s in regions],certificados=certs,
                filas=[dict(t=L[j]["t"],nucleo=recorded[j], exterior=outer[j],
                            Sx=[float(raw[j,1,2]),float(new_core[j])],
                            resto=[outer_before[j].tolist(),outer_after[j].tolist()]) for j in range(START,N)])


if __name__ == "__main__":
    m.cont.main(study,HERE/"resultado.json")
