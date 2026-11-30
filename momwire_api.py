"""Experimental direct Momwire API, single voltage feed, SI units."""
import argparse
import json
import math
import time
from pathlib import Path
import numpy as np
import momwire
from momwire.bspline import BSplineSolver
from momwire.razor import RazorSolver
from momwire._far_readout import Ground, pattern_fields
from momwire.deck import parse, build_solver

VERSION = "0.99.0"
C = 299792458.0

def solve(model, basis):
    allowed = {"wires", "n_per_edge_per_wire", "feed_wire_index", "feed_arclength",
               "wire_radius", "wire_conductivity", "insulation_radius",
               "insulation_eps_r", "insulation_loss_tangent", "ground",
               "frequencies_mhz", "theta_deg", "phi_deg", "reference_ohm"}
    if set(model) - allowed:
        raise ValueError("Unknown model keys: " + str(set(model) - allowed))
    kw = {k: model[k] for k in allowed & model.keys()
          if k not in {"ground", "frequencies_mhz", "theta_deg", "phi_deg", "reference_ohm"}}
    kw["wires"] = [np.asarray(w, dtype=float) for w in kw["wires"]]
    kw["exact_kernel"] = "auto"
    ground = model.get("ground", {"kind": "free"})
    kind = ground["kind"]
    if kind == "free":
        g = Ground("free")
    elif kind == "pec":
        kw["ground_z"] = 0.0
        g = Ground("pec")
    elif kind == "sommerfeld":
        eps, sigma = float(ground["eps_r"]), float(ground["sigma"])
        kw.update(ground_z=0.0, ground_eps=(eps, sigma), ground_model="sommerfeld")
        g = Ground("sommerfeld", eps, sigma)
    else:
        raise ValueError("Unsupported ground")
    if basis == "bs2":
        cls = BSplineSolver
        kw["degree"] = 2
    else:
        cls = RazorSolver
        kw["nec5_quadrature"] = True
    z0 = float(model.get("reference_ohm", 50))
    if not math.isfinite(z0) or z0 <= 0:
        raise ValueError("Invalid reference impedance")
    theta = np.asarray(model.get("theta_deg", list(range(0, 181 if kind == "free" else 91, 5))), dtype=float)
    phi = np.asarray(model.get("phi_deg", list(range(0, 361, 10))), dtype=float)
    if (theta.ndim != 1 or phi.ndim != 1 or not theta.size or not phi.size
        or not np.isfinite(theta).all() or not np.isfinite(phi).all()
        or (theta < 0).any() or (theta > (180 if kind == "free" else 90)).any()):
        raise ValueError("Invalid angular grid")
    rows = []
    start = time.perf_counter()
    for f in model["frequencies_mhz"]:
        f = float(f)
        if not math.isfinite(f) or f <= 0:
            raise ValueError("Invalid frequency")
        solver = cls(**kw, wavelength=C/(f*1e6))
        z, coeffs = solver.compute_impedance()
        z = complex(np.asarray(z).reshape(-1)[0])
        if not math.isfinite(z.real) or not math.isfinite(z.imag) or z.real <= 0:
            raise ValueError("Non-passive or nonfinite impedance")
        gamma = abs((z-z0)/(z+z0))
        if gamma >= 1:
            raise ValueError("Invalid reflection coefficient")
        # The constructors default to a single 1 V peak voltage feed.
        pin = 0.5 * (1/z).real
        mid, moment, _, _ = solver.element_currents(coeffs)
        _, _, gv, gh = pattern_fields(mid, moment, 2*math.pi*f*1e6/C,
                                      theta, phi, g, 0.0, f*1e6, pin)
        gain = 10*np.log10(np.maximum(gv+gh, 1e-20))
        rows.append({"frequency_mhz": f, "r_ohm": z.real, "x_ohm": z.imag,
                     "swr": (1+gamma)/(1-gamma), "gain_dbi": gain.tolist(),
                     "peak_gain_dbi": float(gain.max())})
    if not rows:
        raise ValueError("Empty frequency list")
    return {"schema": "momwire-api-experimental-1", "momwire_version": VERSION,
            "solver": basis, "accelerated": bool(momwire.accelerated),
            "accelerator_variant": momwire.accelerator_variant,
            "theta_deg": theta.tolist(), "phi_deg": phi.tolist(),
            "reference_ohm": z0, "results": rows,
            "elapsed_s": time.perf_counter()-start}

def solve_nec(path, basis):
    # Preserve existing NEC-2 reader as a distinct, impedance-only mode.
    model = parse(path.read_text(encoding="utf-8"))
    built = build_solver(model, basis=basis)
    if len(built.ports.feed_ports) != 1:
        raise ValueError("NEC mode requires exactly one feed")
    sol = built.solver.compute_port_solution()
    feed = built.ports.feed_ports[0]
    z = complex(1/sol.y[feed, feed])
    return {"schema": "momwire-nec-first-group-1", "solver": basis,
            "momwire_version": VERSION, "accelerated": bool(momwire.accelerated),
            "r_ohm": z.real, "x_ohm": z.imag,
            "scope": "first execute group only; impedance only"}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--solver", choices=["bs2", "razor2p"], required=True)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--allow-unaccelerated", action="store_true")
    a = p.parse_args()
    if not momwire.accelerated and not a.allow_unaccelerated:
        p.error("C++ accelerator unavailable")
    if a.input.resolve() == a.output.resolve():
        p.error("Input and output must differ")
    if a.input.suffix.lower() == ".json":
        result = solve(json.loads(a.input.read_text(encoding="utf-8")), a.solver)
    elif a.input.suffix.lower() == ".nec":
        result = solve_nec(a.input, a.solver)
    else:
        p.error("Expected JSON or NEC input")
    a.output.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n", encoding="utf-8")

if __name__ == "__main__":
    main()
