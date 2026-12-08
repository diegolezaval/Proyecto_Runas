"""Recalcula sólo la fuente no lineal en las retomas del dominio creciente."""
import argparse
import hashlib
import json
import sys
from contextlib import redirect_stdout
from decimal import Decimal, localcontext
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

ESTUDIO = Path(__file__).resolve().parent.parent
ORIGEN = ESTUDIO.parent
RESERVA = ORIGEN.parent
REPO = RESERVA.parent.parent
sys.path[:0] = [str(p) for p in (
    ESTUDIO, ORIGEN, RESERVA / "calibracion_ciega_lector_20261207",
    RESERVA / "proyector_espacial_20261207", RESERVA / "separacion_causal_nativa_20261206",
    RESERVA / "puerto_direccional_r60_20261206",
)]
from ligado import spatial
from par import compare_kernel, run, setup


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def exact_ratio(value):
    num, den = value.as_integer_ratio()
    return Decimal(num) / Decimal(den)


def projection_decimal(fields, coefficients, weights):
    """Suma con signo en la base FV publicada, incluidos sus valores subnormales."""
    quartic, trilinear, mixed = (Decimal.from_float(float(k)) for k in coefficients)
    sums = [[Decimal(0), Decimal(0)] for _ in range(3)]
    for (a0, b0, c0), (left, right) in zip(fields.T, weights):
        a, b, c = (Decimal.from_float(float(x)) for x in (a0, b0, c0))
        density = a*a + b*b
        pot = 2*quartic*density + trilinear*c + mixed*c*c/2
        source = (-pot*a, -pot*b, -(trilinear + mixed*c)*density)
        for component, value in enumerate(source):
            sums[component][0] += left*value
            sums[component][1] += right*value
    return np.array(sums, dtype=float)


def compare_native(lib, theta, fields, weights, expected):
    """Llama a crecer.c:toma con los dos pesos físicos y corrección de operador cero."""
    n = fields.shape[1]
    q = np.zeros((3, n+2))
    q[:, 1:n+1] = fields
    zeros = np.zeros(n)
    native = np.zeros(30)
    lib.toma(n, n, 0, np.empty(0, dtype=np.int32), theta, q, q, zeros, zeros,
             np.asarray(weights[0], dtype=float), np.asarray(weights[1], dtype=float),
             zeros, zeros, np.empty(0), native, 1)
    actual = native[:6].reshape(2, 3).T
    # Escala anterior a las cancelaciones para comparar dos acumulaciones de la fuente.
    a, b, c = np.abs(fields.astype(np.longdouble))
    density = a*a + b*b
    quartic, trilinear, mixed = np.abs(theta[2:])
    monomials = 2*quartic*density + trilinear*c + mixed*c*c/2
    scales = np.array([monomials*a, monomials*b, (trilinear + mixed*c)*density]) @ np.abs(weights).T
    tol = (4*(n+32)*np.finfo(float).eps)*scales + (n+32)*np.finfo(float).tiny
    error = np.abs(actual-expected)
    if not np.all(error <= tol):
        raise ValueError("Las proyecciones independientes discrepan más que su margen numérico")
    return error, float(np.max(error/tol))


def one_branch(name, pair, historical, previous, basis, mass_weights, decweights, grid, lib):
    path = pair / f"abierto_{name}"
    manifest = json.loads((path / "COMPLETO.json").read_text())
    signed = historical[name]["sha256"]
    if manifest["inicio"] != (0 if name == "original" else -384) or manifest["fin"] != 900:
        raise ValueError(f"Manifiesto incompatible: {path}")
    files = sorted(path.glob("tau*.npz"), key=lambda p: int(p.stem[3:]))
    if {p.stem[3:] for p in files} != set(previous["retomas"]):
        raise ValueError(f"Cortes distintos del archivo de {name}")
    # Los NPZ de retoma incluyen tiempo de ejecución. Identificar la trayectoria
    # con las series nativas y el lanzamiento, que sí tienen huellas reproducibles.
    tables = ["inicio.npz", "sondas.npy", "proyeccion_y_cola.npy"]
    if name == "adelantada":
        tables.append("empalme.npz")
    for filename in tables:
        if digest(path / filename) != signed[filename]:
            raise ValueError(f"Historia nativa distinta en {name}/{filename}")
    snapshots = {}
    max_error = np.zeros((3, 2))
    max_ratio = 0.
    for p in files:
        if digest(p) != manifest["sha256"][p.name]:
            raise ValueError(f"Huella incorrecta en {p}")
        with np.load(p, allow_pickle=False) as data:
            t = int(data["tau"])
            q, v = data["q"], data["v"]
            if p.stem != f"tau{t}" or q.shape != (3, int(data["top"])+1) or v.shape != q.shape:
                raise ValueError(f"Estado incompatible en {p}")
            n = min(q.shape[1]-1, len(mass_weights))
            for arr, key in ((q, "proyeccion_q"), (v, "proyeccion_v")):
                old = (arr[:, 1:n+1].astype(np.longdouble)*np.sqrt(mass_weights[:n])) @ basis[:, :n].T
                if not np.array_equal(old.astype(float), previous["retomas"][str(t)][key]):
                    raise ValueError(f"No se reproduce {name}, τ={t}, {key}")
            fields = q[:, 1:n+1]
            weights = basis[:, :n]*np.sqrt(mass_weights[:n])
            projected = projection_decimal(fields, grid.theta[2:], decweights[:n])
            err, ratio = compare_native(lib, grid.theta, fields, weights, projected)
            max_error = np.maximum(max_error, err)
            max_ratio = max(max_ratio, ratio)
            snapshots[str(t)] = {
                "F_M2": projected.tolist(),
                "sha256_q": hashlib.sha256(q.astype("<f8", copy=False).tobytes()).hexdigest(),
                "sha256_v": hashlib.sha256(v.astype("<f8", copy=False).tobytes()).hexdigest(),
            }
    return {"retomas": snapshots, "max_error_absoluto_nativo": max_error.tolist(),
            "max_fraccion_margen_numerico": max_ratio}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("par", type=Path, help="directorio con abierto_original y abierto_adelantada")
    parser.add_argument("--reconstruir-vacio", action="store_true",
                        help="reproduce los dos lanzamientos históricos en un directorio vacío")
    parser.add_argument("--precision", choices=(64, 96), type=int, default=64,
                        help="cifras decimales de la acumulación antes de exportar a binary64")
    args = parser.parse_args()
    if args.reconstruir_vacio:
        args.par.mkdir(parents=True, exist_ok=True)
        if any(args.par.iterdir()):
            parser.error("--reconstruir-vacio requiere un directorio vacío")
    archive = json.loads((ESTUDIO / "RETOMAS.json").read_text())
    historical = json.loads((ORIGEN / "PAR_RECIBO.json").read_text())["huellas_y_tiempos"]["abierto"]
    lam, basis, _, _, _, w, _ = spatial()
    with TemporaryDirectory() as tmp, localcontext() as ctx:
        ctx.prec = args.precision
        config = setup(REPO, Path(tmp))
        grid, lib = config[:2]
        if args.reconstruir_vacio:
            if not compare_kernel(grid, lib)["q_v_sondas_identicos"]:
                raise ValueError("El control del integrador de vacío ha fallado")
            with redirect_stdout(sys.stderr):
                for name in ("original", "adelantada"):
                    run(args.par, "abierto", name, 900, config)
        # z son las componentes en coordenadas ortonormales, w es la masa de la celda.
        decweights = []
        for modal_components, cell_mass in zip(basis.T, w):
            root_mass = exact_ratio(cell_mass).sqrt()
            decweights.append(tuple(exact_ratio(x)*root_mass for x in modal_components))
        result = {"componentes": ["Re Phi", "Im Phi", "chi"], "lambda": list(map(float, lam)),
                  "acoplamientos_malla": grid.theta.tolist()}
        for name in ("original", "adelantada"):
            result[name] = one_branch(name, args.par, historical, archive[name], basis, w,
                                      decweights, grid, lib)
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
