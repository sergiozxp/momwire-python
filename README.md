# momwire-python: API directa de Momwire 0.99.0 (Linux)

`momwire_api.py` entrega un modelo de antena en **JSON** a los solvers **BS2** y **Razor2P** de
[Momwire](https://github.com/stevenmburns/momwire) y devuelve los resultados en **JSON**.
No pasa por el lector de archivos NEC, por lo que permite usar capacidades que ese formato no admite:
forro dieléctrico de los conductores, hilos enterrados, conductividad y radio por hilo, cargas RLC
distribuidas, kernel extendido, corrientes y campos lejanos complejos.

No modifica ni redistribuye Momwire: instala `momwire==0.99.0` desde PyPI. Requiere Linux de 64 bits
(probado en Ubuntu) con la aceleración C++ de Momwire.

## Instalación en Linux (Ubuntu)

```bash
sudo apt update && sudo apt -y install git python3 python3-venv python3-pip build-essential
cd ~ && git clone https://github.com/sergiozxp/momwire-python.git
cd momwire-python
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements-api.txt
.venv/bin/pip show momwire | head -2      # debe decir Version: 0.99.0
```

## Instalación en Windows (Ubuntu en WSL)

Momwire se usa en Windows a través de Ubuntu en WSL (Subsistema de Windows para Linux).

1. En PowerShell, instala Ubuntu:

   ```powershell
   wsl --install -d Ubuntu-24.04
   ```

   Al terminar, Ubuntu pide crear un usuario y una contraseña de Linux.

2. Comprueba la instalación (en PowerShell):

   ```powershell
   wsl -l -v
   ```

   Debe aparecer `Ubuntu-24.04` con VERSION 2.

3. Abre Ubuntu (`wsl -d Ubuntu-24.04`) y sigue los pasos de **Instalación en Linux**.

Los archivos de Windows se ven desde Ubuntu en `/mnt/c/...`, y los de Ubuntu desde el Explorador de
Windows en **Linux → Ubuntu-24.04**. Para ejecutar desde Windows sin abrir Ubuntu:

```powershell
wsl -d Ubuntu-24.04 -- bash -lc "~/momwire-python/.venv/bin/python ~/momwire-python/momwire_api.py --solver bs2 entrada.json salida.json"
```

(con la consola situada en la carpeta de Windows que contiene `entrada.json`).

## Uso

```bash
.venv/bin/python momwire_api.py --solver bs2 examples/api_dipole_bare.json salida.json
.venv/bin/python momwire_api.py --solver razor2p examples/api_dipole_bare.json salida.json
```

Sin aceleración C++ el programa se niega a correr (salvo `--allow-unaccelerated`, solo para pruebas).

## JSON de entrada (resumen)

Unidades SI; frecuencias en MHz y ángulos en grados. Detalle completo en [`docs/direct-api.md`](docs/direct-api.md).

| Clave | Contenido |
|---|---|
| `wires` | hilos como polilíneas `[[x,y,z],…]`; z < 0 = hilo enterrado |
| `n_per_edge_per_wire` | segmentos por tramo de cada hilo |
| `feed_wire_index`, `feed_arclength` | hilo y posición (m desde su inicio) de la fuente de 1 V |
| `wire_radius` | radio en m (número o lista por hilo) |
| `wire_conductivity` | conductividad en S/m (número o lista por hilo) |
| `insulation_radius`, `insulation_eps_r`, `insulation_loss_tangent` | forro dieléctrico |
| `distributed_rlc` | cargas RLC distribuidas por hilo |
| `junctions` | uniones entre extremos de hilos |
| `extended_kernel` | kernel extendido de hilo delgado |
| `ground` | `free`, `pec`, `reflection` o `sommerfeld` (con `eps_r` y `sigma`) |
| `frequencies_mhz` | lista de frecuencias (barrido) |
| `theta_deg`, `phi_deg` | malla del patrón |
| `reference_ohm` | impedancia de referencia de la ROE (50 por defecto) |

Ejemplo mínimo (dipolo de cobre sobre suelo real):

```json
{
  "wires": [[[-2.5, 0, 3], [2.5, 0, 3]]],
  "n_per_edge_per_wire": [[20]],
  "feed_wire_index": 0, "feed_arclength": 2.5,
  "wire_radius": 0.001, "wire_conductivity": 58000000,
  "ground": {"kind": "sommerfeld", "eps_r": 13, "sigma": 0.005},
  "frequencies_mhz": [7.0],
  "theta_deg": [0, 30, 60, 90], "phi_deg": [0, 90]
}
```

## JSON de salida (`momwire-api-3`, resumen)

Raíz: versión de Momwire, solver, aceleración, suelo, malla angular, avisos y una lista `results`
con una entrada por frecuencia:

| Campo | Contenido |
|---|---|
| `frequency_mhz` | frecuencia |
| `r_ohm`, `x_ohm` | impedancia de entrada |
| `swr`, `return_loss_db`, `reflection_coefficient` | respecto de `reference_ohm` |
| `feed_current_a`, `input_power_w` | corriente y potencia de entrada (fuente de 1 V pico) |
| `gain_dbi`, `gain_theta_dbi`, `gain_phi_dbi` | ganancia total y por polarización `[theta][phi]` |
| `e_theta`, `e_phi` | campos lejanos complejos |
| `peak_gain_dbi`, `peak_direction` | máximo de la malla |
| `currents` | corrientes por elemento (punto medio y momento I·dl) |

## Ejemplos

En `examples/`: dipolo desnudo, dipolo con forro, hilo enterrado con forro y V invertida con barrido.

## Limitaciones

**De esta API (Momwire sí las admite en su lector NEC):** una sola fuente de tensión; sin líneas de
transmisión (`TL`), redes de dos puertas (`NT`) ni cargas concentradas (`LD` 0, 1 y 4). Se agregarán en
etapas posteriores.

**Del propio Momwire:** Razor2P exige la fuente sobre un nudo (extremo de segmento) y detecta las
uniones por la geometría. Ver [`docs/direct-api.md`](docs/direct-api.md).

## Versión, fuente y licencias

- [`momwire 0.99.0` en PyPI](https://pypi.org/project/momwire/0.99.0/); código upstream:
  [stevenmburns/momwire](https://github.com/stevenmburns/momwire) (licencia MIT).
- Este repositorio contiene solo la interfaz, la documentación y los ejemplos.
