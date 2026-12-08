"""Comparación de dos implementaciones, sin un solo avance de Verlet."""
import ctypes as C
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import subprocess

import numpy as np

from fuerzas_m2 import benchmark, force

root = Path(sys.argv[1]).resolve()
source = Path(sys.argv[2]).resolve()
theta = benchmark(root)
assert np.allclose(theta, [1, 1e4, 99, 1414.213562373095, 100], rtol=2e-15, atol=0)
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
orders = [[1e-4,-2e-4,3e-5], [4e-4,7e-4,-4e-3], [1e-3,0.,0.], [0.,0.,1e-3]]
report = []
with tempfile.TemporaryDirectory() as tmp:
    so = Path(tmp)/'fu.so'
    subprocess.run(['cc','-O2','-ffp-contract=off','-fPIC','-shared',str(source),'-o',str(so)], check=True)
    t = C.CDLL(str(so)).toma
    dp = np.ctypeslib.ndpointer(np.float64, flags='C_CONTIGUOUS')
    ip = np.ctypeslib.ndpointer(np.int32, flags='C_CONTIGUOUS')
    t.argtypes = [C.c_int]*3 + [ip] + [dp]*11 + [C.c_int]
    t.restype = None
    n, j = 2402, 2401
    for fields in orders:
        q = np.zeros((3,n+2)); q[:,j] = fields
        v = q*0
        w = np.zeros(n); w[j-1]=1
        zeros = w*0
        out = np.zeros(30)
        t(n,j,1,np.array([j],np.int32),theta,q,v,w,zeros,zeros,zeros,zeros,zeros,np.zeros(6),out,1)
        python = force(np.asarray(fields,np.longdouble),theta).astype(float)
        read = out[21:24]
        np.testing.assert_allclose(read,python,rtol=5e-15,atol=1e-24)
        report.append(dict(q=fields,python=python.tolist(),registrador_C=read.tolist()))
    np.testing.assert_allclose(report[0]['python'],
        [-4.243635187119285e-6,8.48727037423857e-6,-7.071082811865475e-5],
        rtol=5e-15,atol=0)
print(json.dumps(dict(theta=theta.tolist(),casos=report, M2_pasos_nuevos=0,
    sha256={str(p.relative_to(root)) if p.is_relative_to(root) else p.name:digest(p) 
    for p in (root/'herramientas/modelo_m2.py',root/'datos/theta_comun.json',source)}),indent=2,sort_keys=True))
