"""Speed comparison: direct API vs Momwire's NEC-5 drop-in launcher (deck path) on the same dipoles.

    python -m tests.benchmark [--out benchmark.json] [--repeat 3]

Both routes call the same solvers; the difference is process start-up, the deck reader and printout.
Times are wall-clock for a whole process (what a web service pays per request) and for the in-process solve."""
import argparse
import json
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import momwire
import momwire_api as A

ROOT = Path(__file__).resolve().parent.parent
MODEL = {"wires": [[[-5.05, 0, 10], [5.05, 0, 10]]], "n_per_edge_per_wire": [[22]], "feed_wire_index": 0,
         "feed_arclength": 5.05, "wire_radius": 0.001, "wire_conductivity": 58000000,
         "ground": {"kind": "sommerfeld", "eps_r": 13, "sigma": 0.005}, "frequencies_mhz": [14.1],
         "theta_deg": list(range(0, 91, 5)), "phi_deg": list(range(0, 361, 10))}
DECK = """CM dipolo 14.1 MHz
CE
GW 1 22 -5.05 0 10 5.05 0 10 0.001
GE 1
GN 2 0 0 0 13 0.005
LD 5 0 0 0 58000000 0 0
EX 0 1 11 0 1 0
FR 0 1 0 0 14.1 0
RP 0 19 37 1000 0 0 5 10
EN
"""


def wall(cmd, cwd):
    t = time.perf_counter()
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=1800)
    return time.perf_counter() - t, r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--allow-unaccelerated", action="store_true")
    a = ap.parse_args()
    out = {"momwire_version": A.version(), "accelerated": bool(momwire.accelerated), "rows": []}
    flag = ["--allow-unaccelerated"] if a.allow_unaccelerated else []
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "m.json").write_text(json.dumps(MODEL))
        (d / "EZN5.NEC").write_text(DECK)
        for solver in ("bs2", "razor2p"):
            api, deck, inproc = [], [], []
            for _ in range(a.repeat):
                t, rc = wall([sys.executable, str(ROOT / "momwire_api.py"), "--solver", solver, *flag, "m.json", "out.json"], d)
                assert rc == 0
                api.append(t)
                inproc.append(json.loads((d / "out.json").read_text())["results"][0]["elapsed_s"])
            mod = "momwire.dropin.nec5"
            for _ in range(a.repeat):
                env_solver = ["-c", "import sys,runpy;sys.argv=['x','EZN5.NEC','NEC5.OUT'];runpy.run_module('%s',run_name='__main__')" % mod]
                t, rc = wall([sys.executable, *env_solver], d)
                deck.append(t)
            out["rows"].append({"solver": solver, "api_process_s": statistics.median(api), "api_solve_s": statistics.median(inproc),
                                "deck_launcher_process_s": statistics.median(deck)})
            print(out["rows"][-1])
    if a.out:
        Path(a.out).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
