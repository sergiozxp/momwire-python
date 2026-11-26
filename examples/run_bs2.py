#!/usr/bin/env python3
"""Resuelve un deck NEC-2 con el BSplineSolver degree-2 (bs2) de momwire."""

from __future__ import annotations

import argparse
from pathlib import Path

from momwire import accelerated, accelerator_variant
from momwire.deck import build_solver, parse


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Ejecuta un archivo NEC compatible usando momwire BS2."
    )
    parser.add_argument(
        "deck",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("dipole_free.nec"),
        help="archivo NEC de entrada (predeterminado: dipole_free.nec)",
    )
    args = parser.parse_args()

    text = args.deck.read_text(encoding="utf-8")
    model = parse(text)
    built = build_solver(model, basis="bs2")
    solution = built.solver.compute_port_solution()

    if not built.ports.feed_ports:
        raise SystemExit("El deck no produjo ningún puerto de alimentación EX.")

    feed = built.ports.feed_ports[0]
    admittance = solution.y[feed, feed]
    if abs(admittance) == 0:
        raise SystemExit("La admitancia del puerto es cero; no se puede calcular Z.")

    impedance = 1.0 / admittance
    print(f"Archivo: {args.deck}")
    print("Solucionador: BSplineSolver, Galerkin B-spline degree 2 (bs2)")
    print(f"Impedancia de entrada: {impedance.real:.6f} {impedance.imag:+.6f}j ohm")
    print(f"Acelerador C++ cargado: {'sí' if accelerated else 'no'}")
    print(f"Variante del acelerador: {accelerator_variant or 'ninguna'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

