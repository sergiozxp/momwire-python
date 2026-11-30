"""Direct Momwire Python API (JSON in, JSON out), SI units, one voltage feed.

Reuses Momwire's own solver classes and far-field readout; nothing electromagnetic
is reimplemented here.  A JSON model is turned into the keyword arguments of the
solver constructors that Momwire's deck front ends use, so every feature the
constructor accepts (conductivity, dielectric jackets, distributed RLC, junctions,
reflection-coefficient / Sommerfeld / PEC ground, buried wires) is reachable without
going through a NEC dialect reader.  Features a solver does not serve are refused
with the solver's own capability sentence rather than ignored.
"""
import argparse
import json
import math
import time
import warnings
from importlib import metadata
from pathlib import Path

import numpy as np
import momwire
from momwire._far_readout import Ground, pattern_fields
from momwire._wire_loading import DistributedRLC
from momwire.deck import BASES, build_solver, parse
from momwire.deck._solver import port_kwargs

SCHEMA = "momwire-api-3"
C = 299792458.0

# Solvers exposed in this stage: Momwire's own BS2 and Razor2P bases (momwire.deck.BASES).
SOLVERS = ("bs2", "razor2p")

KEYS = {"wires", "n_per_edge_per_wire", "feed_wire_index", "feed_arclength",
        "wire_radius", "wire_conductivity", "insulation_radius", "insulation_eps_r",
        "insulation_loss_tangent", "distributed_rlc", "junctions", "extended_kernel",
        "ground", "frequencies_mhz", "theta_deg", "phi_deg", "reference_ohm"}
PASS_THROUGH = ("n_per_edge_per_wire", "feed_wire_index", "feed_arclength", "wire_radius",
                "wire_conductivity", "insulation_radius", "insulation_eps_r",
                "insulation_loss_tangent")


def version():
    try:
        return metadata.version("momwire")
    except metadata.PackageNotFoundError:
        return getattr(momwire, "__version__", None)


def solver_entry(basis):
    """(class, fixed kwargs) of one solver name."""
    if basis not in SOLVERS:
        raise ValueError("Unknown solver %r; available: %s" % (basis, ", ".join(SOLVERS)))
    cls, kw = BASES[basis]
    return cls, dict(kw)


def _ground(ground, kw):
    kind = ground.get("kind", "free")
    extra = set(ground) - {"kind", "eps_r", "sigma"}
    if extra:
        raise ValueError("Unknown ground keys: " + str(sorted(extra)))
    if kind == "free":
        return Ground("free"), kind
    kw["ground_z"] = 0.0
    if kind == "pec":
        return Ground("pec"), kind
    if kind not in ("reflection", "sommerfeld"):
        raise ValueError("Unsupported ground kind %r (free, pec, reflection, sommerfeld)" % kind)
    eps, sigma = float(ground["eps_r"]), float(ground["sigma"])
    kw["ground_eps"] = (eps, sigma)
    if kind == "sommerfeld":
        kw["ground_model"] = "sommerfeld"
    return Ground("sommerfeld" if kind == "sommerfeld" else "refl", eps, sigma), kind


def _check_features(cls, kw, wires, kind):
    cap = cls.capabilities
    if any(float(w[:, 2].min()) < 0 for w in wires) and kind != "free" and not cap.buried:
        raise ValueError("wires below the ground plane: " + cap.refusal("buried"))
    loading = any(kw.get(k) is not None for k in
                  ("wire_conductivity", "insulation_radius", "distributed_rlc"))
    if loading and not cap.wire_loading:
        raise ValueError("wire loading / insulation: " + cap.refusal("wire_loading"))
    if (kw.get("extended_kernel") and not cap.extended_kernel):
        raise ValueError("extended_kernel: " + cap.refusal("extended_kernel"))


def build_kwargs(model, basis):
    """Constructor kwargs (without wavelength) for ``model`` on ``basis``."""
    if set(model) - KEYS:
        raise ValueError("Unknown model keys: " + str(sorted(set(model) - KEYS)))
    for needed in ("wires", "n_per_edge_per_wire", "frequencies_mhz"):
        if needed not in model:
            raise ValueError("Missing model key: " + needed)
    cls, kw = solver_entry(basis)
    wires = [np.asarray(w, dtype=float) for w in model["wires"]]
    kw["wires"] = wires
    for k in PASS_THROUGH:
        if model.get(k) is not None:  # JSON null means "not set" (some solvers refuse the key itself)
            kw[k] = model[k]
    if "distributed_rlc" in model:
        kw["distributed_rlc"] = [None if d is None else DistributedRLC(**d)
                                 for d in model["distributed_rlc"]]
    if model.get("extended_kernel"):
        kw["extended_kernel"] = True
    kw.update(port_kwargs(cls, junctions=[[tuple(e) for e in j] for j in model["junctions"]]
                          if model.get("junctions") else None))
    g, kind = _ground(model.get("ground", {"kind": "free"}), kw)
    _check_features(cls, kw, wires, kind)
    return cls, kw, g, kind


def solve(model, basis):
    cls, kw, g, kind = build_kwargs(model, basis)
    z0 = float(model.get("reference_ohm", 50))
    if not math.isfinite(z0) or z0 <= 0:
        raise ValueError("Invalid reference impedance")
    theta = np.asarray(model.get("theta_deg", list(range(0, 181 if kind == "free" else 91, 5))), dtype=float)
    phi = np.asarray(model.get("phi_deg", list(range(0, 361, 10))), dtype=float)
    if (theta.ndim != 1 or phi.ndim != 1 or not theta.size or not phi.size
            or not np.isfinite(theta).all() or not np.isfinite(phi).all()
            or (theta < 0).any() or (theta > (180 if kind == "free" else 90)).any()):
        raise ValueError("Invalid angular grid")
    ground_z = 0.0 if kind != "free" else None
    rows, notes = [], []
    start = time.perf_counter()
    for f in model["frequencies_mhz"]:
        f = float(f)
        if not math.isfinite(f) or f <= 0:
            raise ValueError("Invalid frequency")
        t0 = time.perf_counter()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            solver = cls(**kw, wavelength=C / (f * 1e6))
            z, coeffs = solver.compute_impedance()
            z = complex(np.asarray(z).reshape(-1)[0])
            if not math.isfinite(z.real) or not math.isfinite(z.imag) or z.real <= 0:
                raise ValueError("Non-passive or nonfinite impedance at %g MHz" % f)
            gamma = abs((z - z0) / (z + z0))
            if gamma >= 1:
                raise ValueError("Invalid reflection coefficient at %g MHz" % f)
            # The constructors default to a single 1 V peak voltage feed.
            pin = 0.5 * (1 / z).real
            mid, moment, _, _ = solver.element_currents(coeffs)
            et, ep, gv, gh = pattern_fields(mid, moment, 2 * math.pi * f * 1e6 / C,
                                            theta, phi, g, ground_z, f * 1e6, pin)
        notes += sorted({"%g MHz: %s" % (f, str(w.message)) for w in caught})
        db = lambda a: (10 * np.log10(np.maximum(a, 1e-20))).tolist()
        gain = 10 * np.log10(np.maximum(gv + gh, 1e-20))
        i_feed = 1 / z  # 1 V peak source
        k = np.unravel_index(int(np.argmax(gain)), gain.shape)
        wl = C / (f * 1e6)
        rows.append({"frequency_mhz": f, "wavelength_m": wl, "r_ohm": z.real, "x_ohm": z.imag,
                     "swr": (1 + gamma) / (1 - gamma), "return_loss_db": -20 * math.log10(max(gamma, 1e-12)),
                     "reflection_coefficient": {"re": ((z - z0) / (z + z0)).real, "im": ((z - z0) / (z + z0)).imag, "abs": gamma},
                     "feed_voltage_v": 1.0, "feed_current_a": {"re": i_feed.real, "im": i_feed.imag, "abs": abs(i_feed)},
                     "input_power_w": pin,
                     "gain_dbi": gain.tolist(), "gain_theta_dbi": db(gv), "gain_phi_dbi": db(gh),
                     "e_theta": {"re": et.real.tolist(), "im": et.imag.tolist()},
                     "e_phi": {"re": ep.real.tolist(), "im": ep.imag.tolist()},
                     "peak_gain_dbi": float(gain.max()),
                     "peak_direction": {"theta_deg": float(theta[k[0]]), "phi_deg": float(phi[k[1]])},
                     "currents": {"midpoint_m": np.asarray(mid).tolist(),
                                  "moment_a_m": {"re": np.asarray(moment).real.tolist(), "im": np.asarray(moment).imag.tolist()}},
                     "elapsed_s": time.perf_counter() - t0})
    if not rows:
        raise ValueError("Empty frequency list")
    return {"schema": SCHEMA, "momwire_version": version(),
            "solver": basis, "accelerated": bool(momwire.accelerated),
            "accelerator_variant": momwire.accelerator_variant,
            "ground": kind, "theta_deg": theta.tolist(), "phi_deg": phi.tolist(),
            "reference_ohm": z0, "results": rows, "advisories": notes,
            "elapsed_s": time.perf_counter() - start}


def solve_nec(path, basis):
    # NEC-2 reader kept as a distinct, impedance-only mode.
    model = parse(path.read_text(encoding="utf-8"))
    built = build_solver(model, basis=basis)
    if len(built.ports.feed_ports) != 1:
        raise ValueError("NEC mode requires exactly one feed")
    sol = built.solver.compute_port_solution()
    feed = built.ports.feed_ports[0]
    z = complex(1 / sol.y[feed, feed])
    return {"schema": "momwire-nec-first-group-1", "solver": basis,
            "momwire_version": version(), "accelerated": bool(momwire.accelerated),
            "r_ohm": z.real, "x_ohm": z.imag,
            "scope": "first execute group only; impedance only"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--solver", choices=SOLVERS, required=True)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--allow-unaccelerated", action="store_true")
    a = p.parse_args(argv)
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
    a.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
