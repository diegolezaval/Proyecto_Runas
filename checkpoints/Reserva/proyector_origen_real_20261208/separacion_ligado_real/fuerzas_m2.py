"""Fuerza no lineal de M2 en una retoma FV; no confundir con los ajustes del pulso."""
import importlib.util
import os
import sys
from pathlib import Path

import numpy as np

def benchmark(root=None):
    if root is None:
        root = Path(os.environ.get('RUNICA_REPO', Path(__file__).resolve().parents[4]))
    path = root / 'herramientas/modelo_m2.py'
    spec = importlib.util.spec_from_file_location('_runica_fuerza_modelo_m2', path)
    model = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = model
    spec.loader.exec_module(model)
    model.require_reference_benchmark()
    b = model.BENCHMARK
    return np.array([b.mass2, b.mediator**2, b.quartic, b.trilinear, b.mixed])

def force(q, theta):
    a, b, chi = q
    quartic, trilinear, mixed = theta[2:].astype(q.dtype)
    rho = a*a + b*b
    g = 2*quartic*rho + trilinear*chi + (mixed/2)*chi*chi
    return np.array([-g*a, -g*b, -(mixed*chi+trilinear)*rho])
