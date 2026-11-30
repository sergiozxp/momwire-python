## API directa de Momwire 0.99.0 (Ubuntu, BS2 y Razor2P)

Interfaz Python que entrega un modelo JSON a Momwire sin pasar por lectores de dialectos NEC.

- Solvers: **BS2** y **Razor2P**, con aceleración C++ (el programa se niega a correr sin ella salvo `--allow-unaccelerated`).
- Entrada JSON: hilos y polilíneas, uniones, conductividad, forro dieléctrico (radio, εr, tangente de pérdidas), RLC distribuido, kernel extendido, suelo libre/PEC/reflexión/Sommerfeld, hilos enterrados, barrido de frecuencia y malla angular.
- Salida JSON (`momwire-api-3`): impedancia, ROE, pérdida de retorno, coeficiente de reflexión, corriente y potencia de entrada, ganancia total y por polarización, campos lejanos complejos, dirección del máximo y corrientes por elemento.
- Instalación: `python3 -m venv v && v/bin/pip install -r requirements-api.txt`; uso: `python momwire_api.py --solver bs2 examples/api_dipole_jacket.json salida.json`.
- Formatos y limitaciones: `docs/direct-api.md`.
- Pruebas de funcionamiento en CI (Ubuntu, aceleración C++ estricta): 27 comprobaciones, incluida la coincidencia con la ruta de decks NEC-5 de Momwire.
- Corrige el workflow de GitHub Actions (YAML inválido).

Pospuesto: otros solvers, comparaciones de velocidad, empaquetado para Windows.
