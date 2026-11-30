import json
from pathlib import Path
import numpy as np
from momwire_api import solve

root = Path(__file__).resolve().parents[1]
bare = json.loads((root/"examples/api_dipole_bare.json").read_text())
jacket = json.loads((root/"examples/api_dipole_jacket.json").read_text())
for basis in ("bs2", "razor2p"):
    a, b = solve(bare, basis), solve(jacket, basis)
    for out in (a,b):
        assert out["accelerated"]
        row = out["results"][0]
        assert np.asarray(row["gain_dbi"]).shape == (7,5)
        assert np.isfinite(row["gain_dbi"]).all()
    za, zb = [complex(x["results"][0]["r_ohm"], x["results"][0]["x_ohm"]) for x in (a,b)]
    print(basis, za, zb, abs(za-zb))
    assert abs(za-zb) > 1e-4, "Jacket must change impedance"
