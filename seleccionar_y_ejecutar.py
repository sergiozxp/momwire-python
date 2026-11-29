#!/usr/bin/env python3
"""Selector de archivos NEC para el ejecutable oficial momwire-nec2c.

No cambia las tarjetas ni convierte el barrido FR: momwire interpreta
el archivo original. Guarda la salida en la carpeta salidas, si existe,
o junto al archivo NEC seleccionado en caso contrario.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox


def main() -> int:
    root = tk.Tk()
    root.withdraw()
    root.update()

    if len(sys.argv) != 2:
        messagebox.showerror("momwire", "No se recibio la ruta del motor.")
        root.destroy()
        return 2

    engine = Path(sys.argv[1])
    if not engine.is_file():
        messagebox.showerror("momwire", f"No se encontro el motor:\n{engine}")
        root.destroy()
        return 2

    selection = filedialog.askopenfilename(
        parent=root,
        title="Seleccione el archivo NEC de la antena",
        initialdir=str(Path(__file__).resolve().parent),
        filetypes=[("Archivos NEC", "*.nec"), ("Todos los archivos", "*.*")],
    )
    if not selection:
        root.destroy()
        return 0

    source = Path(selection)
    # Dos niveles por encima de la carpeta del script: C:\\antenas\\salidas\n    output_dir = Path(__file__).resolve().parent.parent.parent / "salidas"\n    if not output_dir.is_dir():\n        output_dir = source.parent\n    destination = output_dir / (source.stem + "_momwire.out")
    diagnostics = source.with_name(source.stem + "_momwire_error.txt")

    if destination.exists() and not messagebox.askyesno(
        "Archivo existente",
        f"El archivo de salida ya existe:\n{destination}\n\n¿Desea reemplazarlo?",
        parent=root,
    ):
        root.destroy()
        return 0

    print(f"Archivo NEC: {source}", flush=True)
    print("Motor: momwire-nec2c (entrada NEC original, sin cambios)", flush=True)
    print("El motor interpreta las tarjetas NEC admitidas; otras pueden rechazarse.", flush=True)
    print("Ejecutando...", flush=True)

    try:
        result = subprocess.run(
            [str(engine), str(source), str(destination)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        messagebox.showerror("Error al iniciar momwire", str(exc), parent=root)
        root.destroy()
        return 1

    output = destination.read_text(encoding="utf-8", errors="replace") if destination.exists() else ""
    lines = output.splitlines()
    frequency_blocks = sum(bool(re.search(r"\bFREQUENCY\s*:", line, re.I)) for line in lines)
    pattern_blocks = sum("RADIATION PATTERNS" in line.upper() for line in lines)
    contains_error = "ERROR" in output.upper()

    print(f"Bloques de frecuencia : {frequency_blocks}", flush=True)
    print(f"Bloques de patron : {pattern_blocks}", flush=True)
    if contains_error:
        print("ATENCION: el archivo de salida contiene la palabra ERROR.", flush=True)
    print(f"Archivo de salida: {destination}", flush=True)
    print("Suba este archivo al visor, eligiendo el motor momwire.", flush=True)

    errors = [line.strip() for line in lines if re.match(r"^\s*ERROR\s*:", line, re.I)]
    failed = result.returncode != 0 or not output.strip() or bool(errors)

    if failed:
        report = (
            f"Archivo: {source}\nMotor: {engine}\n"
            f"Codigo de salida: {result.returncode}\n"
            f"Mensajes ERROR en la salida: {len(errors)}\n\n"
            f"STDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}\n\n"
            f"Errores encontrados en .out:\n" + "\n".join(errors)
        )
        diagnostics.write_text(report, encoding="utf-8")
        print(f"No se pudo confirmar la simulacion. Diagnostico: {diagnostics}", flush=True)
        messagebox.showerror(
            "momwire: revisar resultado",
            f"El motor informo un problema o no creo salida valida.\n"
            f"Revise:\n{diagnostics}\n\nY el archivo .out, si existe.",
            parent=root,
        )
        root.destroy()
        return 1

    # Mostrar el resultado en su carpeta sin abrir cuadros de pregunta.
    try:
        subprocess.Popen(["explorer.exe", "/select," + str(destination)])
    except OSError as exc:
        print(f"ATENCION: no se pudo abrir el Explorador de Windows: {exc}", flush=True)
    root.destroy()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
