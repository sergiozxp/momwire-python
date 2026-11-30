"""Validation of momwire_api against Momwire's own deck path and against closed-form relations.

Run:  python -m tests.check_api [--out resultados.json] [--allow-unaccelerated]
Reference numbers marked DECK were printed by Momwire's NEC-5 drop-in (the deck path) for the same
physical model; the API must reproduce them (the deck path cuts a wire at a feed node, i.e. two wires
and a junction, and uses the extended kernel by default, which the JSON below states explicitly).
"""
import argparse
import json
import math
import sys
import warnings

import momwire
import momwire_api as A

warnings.filterwarnings("ignore")
LOG = {"momwire_version": A.version(), "accelerated": bool(momwire.accelerated), "checks": []}
FAILS = []


def check(name, ok, detail=""):
    LOG["checks"].append({"name": name, "ok": bool(ok), "detail": detail})
    print(("ok   " if ok else "FAIL ") + name + (" -- " + detail if detail else ""))
    if not ok:
        FAILS.append(name)


def close(a, b, rel):
    return abs(a - b) <= rel * max(abs(b), 1e-12)


GROUND = {"kind": "sommerfeld", "eps_r": 13, "sigma": 0.005}


def free_dipole(**kw):  # 5 m dipole at 3 m, 20 segments, feed at the centre
    m = {"wires": [[[-2.5, 0, 3], [2.5, 0, 3]]], "n_per_edge_per_wire": [[20]], "feed_wire_index": 0,
         "feed_arclength": 2.5, "wire_radius": 0.001, "wire_conductivity": 58000000,
         "frequencies_mhz": [7.0], "theta_deg": [0, 30, 60, 90], "phi_deg": [0, 90]}
    m.update(kw)
    return m


def split(m, n_each):  # the deck path's mesh: one wire cut at the feed node, joined by a junction
    a, b = m["wires"][0]
    mid = [(a[i] + b[i]) / 2 for i in range(3)]
    return dict(m, wires=[[a, mid], [mid, b]], n_per_edge_per_wire=[[n_each], [n_each]],
                feed_wire_index=0, feed_arclength=math.dist(a, mid), junctions=[[[0, "end"], [1, "start"]]])


def buried(**kw):  # 20 m dipole 0.5 m under soil, 3.5 MHz
    m = {"wires": [[[-10, 0, -0.5], [10, 0, -0.5]]], "n_per_edge_per_wire": [[40]], "feed_wire_index": 0,
         "feed_arclength": 10.0, "wire_radius": 0.0015, "wire_conductivity": 58000000, "ground": GROUND,
         "frequencies_mhz": [3.5], "theta_deg": [0, 30, 60], "phi_deg": [0, 90]}
    m.update(kw)
    return m


def zr(model, solver, i=0):
    r = A.solve(model, solver)["results"][i]
    return r["r_ohm"], r["x_ohm"], r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--allow-unaccelerated", action="store_true")
    a = ap.parse_args()
    if not momwire.accelerated and not a.allow_unaccelerated:
        sys.exit("C++ accelerator unavailable (use --allow-unaccelerated only for local runs)")

    # 1. DECK cross-check, free space (NEC-5 deck: GW 20 segs, EX at node 10, LD 5 copper)
    r, x, g = zr(split(free_dipole(extended_kernel=True), 10), "bs2")
    check("bs2 libre = deck NEC-5 (Z)", close(r, 2.7265, 2e-3) and close(x, -2093.9, 2e-3), "%.4f%+.2fj" % (r, x))
    check("bs2 libre = deck NEC-5 (ganancia 1.50 dBi)", abs(g["peak_gain_dbi"] - 1.50) < 0.02, "%.3f" % g["peak_gain_dbi"])
    r, x, g = zr(free_dipole(), "razor2p")
    check("razor2p libre = deck NEC-5 (Z)", close(r, 2.767, 2e-3) and close(x, -2125.1, 2e-3), "%.4f%+.2fj" % (r, x))
    check("razor2p libre = deck NEC-5 (ganancia 1.49 dBi)", abs(g["peak_gain_dbi"] - 1.49) < 0.02, "%.3f" % g["peak_gain_dbi"])

    # 2. DECK cross-check, buried (NEC-5 deck: GW at z=-0.5, GN 2 Sommerfeld 13/0.005, EX node 20)
    m = buried(extended_kernel=True)
    m.update(wires=[[[-10, 0, -0.5], [0, 0, -0.5]], [[0, 0, -0.5], [10, 0, -0.5]]], n_per_edge_per_wire=[[20], [20]],
             junctions=[[[0, "end"], [1, "start"]]])
    r, x, g = zr(m, "bs2")
    check("bs2 enterrado = deck NEC-5 (Z)", close(r, 152.43, 2e-3) and close(x, 54.98, 5e-3), "%.3f%+.3fj" % (r, x))
    check("bs2 enterrado = deck NEC-5 (patrón theta 0/30/60, phi 0)", all(abs(v - w) < 0.03 for v, w in
          zip((row[0] for row in g["gain_dbi"]), (-25.38, -25.67, -26.85))), str([round(row[0], 2) for row in g["gain_dbi"]]))
    r, x, g = zr(buried(), "razor2p")
    check("razor2p enterrado = deck NEC-5 (Z)", close(r, 154.03, 2e-3) and close(x, 58.56, 5e-3), "%.3f%+.3fj" % (r, x))

    # 3. Insulation, aerial: jacket == radius a' + distributed series L' (exact), and it moves Z strongly
    a_, b_, er = 0.001, 0.003, 3.0
    ap_ = a_ * (b_ / a_) ** ((er - 1) / er)
    L = 2e-7 * (1 - 1 / er) * math.log(b_ / a_)
    air = {"wires": [[[-5.05, 0, 10], [5.05, 0, 10]]], "n_per_edge_per_wire": [[22]], "feed_wire_index": 0,
           "feed_arclength": 5.05, "ground": GROUND, "frequencies_mhz": [14.1], "theta_deg": [0, 90], "phi_deg": [90]}
    for s, (rj, xj) in {"bs2": (71.624, 33.498), "razor2p": (70.686, 26.246)}.items():
        r1, x1, _ = zr(dict(air, wire_radius=a_, insulation_radius=b_, insulation_eps_r=er), s)
        r2, x2, _ = zr(dict(air, wire_radius=ap_, distributed_rlc=[{"kind": "series", "r": 0.0, "l": L, "c": 0.0}]), s)
        r0, x0, _ = zr(dict(air, wire_radius=a_), s)
        check("%s forro aéreo = a'+LD2 L' (exacto)" % s, close(r1, r2, 1e-6) and close(x1, x2, 1e-6), "%.4f%+.4fj" % (r1, x1))
        check("%s forro aéreo = valor de aceptación" % s, close(r1, rj, 1e-3) and close(x1, xj, 1e-3), "%.3f%+.3fj" % (r1, x1))
        check("%s forro aéreo desplaza la reactancia > 50 ohm" % s, x1 - x0 > 50, "bare %.2f, jacket %.2f" % (x0, x1))

    # 4. Insulation, buried: the jacket changes Z a lot, and the soil charge term is NOT an LD 2 term
    for s in ("bs2", "razor2p"):
        r0, x0, _ = zr(buried(wire_conductivity=None), s)
        r1, x1, _ = zr(buried(wire_conductivity=None, insulation_radius=0.0035, insulation_eps_r=3.0), s)
        check("%s forro enterrado cambia R en > 50 %%" % s, r1 > 1.5 * r0, "bare %.1f, jacket %.1f" % (r0, r1))

    # 5. Sweep: reactance rises through zero near the half-wave resonance; SWR consistent with Z
    sw = A.solve({"wires": [[[-10.1, 0, 12], [10.1, 0, 12]]], "n_per_edge_per_wire": [[40]], "feed_wire_index": 0,
                  "feed_arclength": 10.1, "wire_radius": 0.001, "ground": GROUND,
                  "frequencies_mhz": [6.8, 7.0, 7.2, 7.4], "theta_deg": [0, 90], "phi_deg": [90]}, "bs2")["results"]
    xs = [row["x_ohm"] for row in sw]
    check("barrido: X monótona creciente", all(b > a for a, b in zip(xs, xs[1:])), str([round(v, 1) for v in xs]))
    ok = True
    for row in sw:
        z = complex(row["r_ohm"], row["x_ohm"])
        gam = abs((z - 50) / (z + 50))
        ok &= close(row["swr"], (1 + gam) / (1 - gam), 1e-9)
    check("barrido: ROE = (1+|G|)/(1-|G|)", ok)

    # 6. Patterns: free-space half-wave dipole ~2.15 dBi, null on the axis; PEC monopole ~5 dBi at the horizon
    dp = A.solve({"wires": [[[0, 0, -10.1], [0, 0, 10.1]]], "n_per_edge_per_wire": [[40]], "feed_wire_index": 0,
                  "feed_arclength": 10.1, "wire_radius": 0.001, "frequencies_mhz": [7.0],
                  "theta_deg": [0, 45, 90, 135, 180], "phi_deg": [0, 90]}, "bs2")["results"][0]
    gd = dp["gain_dbi"]
    check("patrón dipolo λ/2 libre ≈ 2.1 dBi en el ecuador", abs(gd[2][0] - 2.15) < 0.15, "%.3f" % gd[2][0])
    check("patrón dipolo: simetría theta/180-theta y nulo en el eje", abs(gd[1][0] - gd[3][0]) < 0.01 and gd[0][0] < -30)
    mo = A.solve({"wires": [[[0, 0, 0.0], [0, 0, 10.7]]], "n_per_edge_per_wire": [[20]], "feed_wire_index": 0,
                  "feed_arclength": 0.0, "wire_radius": 0.001, "ground": {"kind": "pec"},
                  "frequencies_mhz": [7.0], "theta_deg": [0, 45, 90], "phi_deg": [0]}, "bs2")["results"][0]
    check("monopolo λ/4 sobre PEC: ≈ 5.2 dBi a 0° de elevación", abs(mo["gain_dbi"][2][0] - 5.2) < 0.4, "%.3f" % mo["gain_dbi"][2][0])

    # 7. Roster: every solver answers the baseline; refusals come from the solver's own capability sentences
    base = free_dipole(ground=GROUND, wire_conductivity=None)
    base["wires"] = [[[-5.05, 0, 10], [5.05, 0, 10]]]
    base.update(n_per_edge_per_wire=[[22]], feed_arclength=5.05, frequencies_mhz=[14.1], theta_deg=[90], phi_deg=[90])
    zs = {}
    for s in A.SOLVERS:
        try:
            zr_, xr_, _ = zr(base, s)
            zs[s] = (zr_, xr_)
        except ValueError as e:
            zs[s] = str(e)
    ok = [s for s, v in zs.items() if isinstance(v, tuple)]
    check("roster: bs1 bs2 bs3 hmatrix arrayblock sinusoidal sg razor2p resuelven", set(ok) >= {
        "bs1", "bs2", "bs3", "hmatrix", "arrayblock", "sinusoidal", "sg", "razor2p"}, ", ".join(sorted(ok)))
    LOG["roster"] = {s: (list(v) if isinstance(v, tuple) else v) for s, v in zs.items()}
    gal = [zs[s] for s in ("bs2", "bs3", "sg", "hmatrix", "arrayblock")]
    check("roster: bs2/bs3/sg/hmatrix/arrayblock coinciden en Z (< 1 %)",
          all(close(v[0], gal[0][0], 1e-2) and abs(v[1] - gal[0][1]) < 1.0 for v in gal))
    try:
        zr(buried(), "hmatrix")
        check("hmatrix rechaza hilos enterrados", False)
    except ValueError as e:
        check("hmatrix rechaza hilos enterrados", "below the ground plane" in str(e))
    try:
        zr(free_dipole(), "pulse")
        check("pulse rechaza pérdidas de conductor", False)
    except ValueError as e:
        check("pulse rechaza pérdidas de conductor", "wire loading" in str(e))

    # 8. Multi-wire: inverted V with a junction at the apex, feed at the apex, bs2 vs sinusoidal
    iv = {"wires": [[[-8, 0, 9], [0, 0, 15]], [[0, 0, 15], [8, 0, 9]]], "n_per_edge_per_wire": [[20], [20]],
          "junctions": [[[0, "end"], [1, "start"]]], "feed_wire_index": 0, "feed_arclength": 10.0,
          "wire_radius": 0.001, "ground": GROUND, "frequencies_mhz": [7.0], "theta_deg": [90], "phi_deg": [90]}
    b2 = zr(iv, "bs2")
    sn = zr(iv, "sinusoidal")
    check("V invertida con unión: bs2 y sinusoidal coinciden (|ΔZ| < 5 %)", abs(complex(*b2[:2]) - complex(*sn[:2])) < 0.05 * abs(complex(*sn[:2])),
          "bs2 %.1f%+.1fj sin %.1f%+.1fj" % (b2[0], b2[1], sn[0], sn[1]))

    # 9. Input validation
    for bad, why in ((dict(free_dipole(), bogus=1), "clave desconocida"), (dict(free_dipole(), frequencies_mhz=[-1]), "frecuencia negativa"),
                     (dict(free_dipole(), theta_deg=[200]), "theta fuera de rango")):
        try:
            A.solve(bad, "bs2")
            check("rechaza " + why, False)
        except (ValueError, TypeError):
            check("rechaza " + why, True)

    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(LOG, fh, indent=1)
    print("\n%d comprobaciones, %d fallos" % (len(LOG["checks"]), len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
