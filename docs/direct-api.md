# API directa de Momwire (JSON → solvers de Momwire 0.99.0)

`momwire_api.py` entrega un modelo JSON a los solvers de Momwire sin pasar por ningún lector de dialecto NEC.
No reimplementa electromagnetismo: construye los mismos argumentos de constructor que usan los lectores de decks
de Momwire (`momwire.deck.BASES`: BS2 y Razor2P), resuelve con `compute_impedance()` y calcula el patrón con
`momwire._far_readout.pattern_fields` (la misma ruta que imprime el RP de NEC-5/NEC-2). Lo que un solver no sirve
se rechaza con la frase de capacidades del propio Momwire; nada se ignora en silencio.

## Uso

```
python momwire_api.py --solver bs2 examples/api_dipole_jacket.json resultado.json
```

Solvers (`--solver`): `bs2` y `razor2p` (los demás solvers de Momwire quedan para una etapa posterior). Sin aceleración C++ el programa se niega a correr salvo
`--allow-unaccelerated` (para pruebas locales). El modo `.nec` (lector NEC-2, solo impedancia del primer grupo) se conserva.

## Formato de entrada (unidades SI; MHz y grados donde se indica)

| clave | tipo | notas |
|---|---|---|
| `wires` | lista de polilíneas `[[x,y,z],…]` | obligatoria; z en m; z < 0 = hilo enterrado |
| `n_per_edge_per_wire` | `[[n,…],…]` | obligatoria; segmentos por tramo de cada hilo |
| `feed_wire_index`, `feed_arclength` | int, m | fuente de tensión de 1 V (una sola); arclength desde el inicio del hilo. Razor2P exige fuente sobre un nudo (extremo de segmento) |
| `wire_radius` | m, número o lista por hilo | obligatoria |
| `wire_conductivity` | S/m (número o lista) | pérdidas de conductor (`LD 5`) |
| `insulation_radius`, `insulation_eps_r`, `insulation_loss_tangent` | m, –, – | forro dieléctrico por hilo; las dos primeras van juntas |
| `distributed_rlc` | lista por hilo de `null` o `{"kind":"series"\|"parallel","r":Ω/m,"l":H/m,"c":F·m}` | `LD 2/3` por metro (la capacitancia es en sentido serie, ver `DistributedRLC` en Momwire) |
| `junctions` | `[[[hilo,"start"\|"end"],…],…]` | uniones declaradas (K ≥ 2 extremos). No se pasan a Razor2P ni a Pulse (detectan la geometría) |
| `extended_kernel` | bool | kernel extendido de hilo delgado (el dialecto NEC-5 lo usa por defecto) |
| `ground` | `{"kind":"free"\|"pec"\|"reflection"\|"sommerfeld","eps_r":…,"sigma":…}` | plano z = 0; `reflection` = coeficiente de reflexión (GN 0 de NEC-2); `sommerfeld` = integral exacta |
| `frequencies_mhz` | lista | un cálculo por frecuencia (barrido) |
| `theta_deg`, `phi_deg` | listas | malla del patrón; theta ≤ 90 con suelo |
| `reference_ohm` | Ω | referencia de la ROE (50 por defecto) |

Claves desconocidas, frecuencias o mallas inválidas, impedancias no pasivas y `null` en claves opcionales
(= no definida) se tratan explícitamente.

## Formato de salida (`momwire-api-3`)

Raíz: `schema`, `momwire_version`, `solver`, `accelerated`, `accelerator_variant`, `ground`, `theta_deg`, `phi_deg`,
`reference_ohm`, `advisories` (avisos de Momwire, p. ej. el de orden 1 de Razor2P), `elapsed_s`, `results[]`.

Cada elemento de `results[]` (una frecuencia):

| campo | contenido |
|---|---|
| `frequency_mhz`, `wavelength_m` | frecuencia y longitud de onda |
| `r_ohm`, `x_ohm` | impedancia de entrada |
| `swr`, `return_loss_db`, `reflection_coefficient{re,im,abs}` | respecto de `reference_ohm` |
| `feed_voltage_v`, `feed_current_a{re,im,abs}`, `input_power_w` | fuente de 1 V pico; potencia = ½ Re(V·I*) |
| `gain_dbi[theta][phi]` | ganancia total sobre potencia aceptada (−200 = nula) |
| `gain_theta_dbi`, `gain_phi_dbi` | componentes vertical (Eθ) y horizontal (Eφ), misma malla |
| `e_theta{re,im}`, `e_phi{re,im}` | campo lejano complejo (normalización de `pattern_fields`: amplitud de campo lejano sin el factor e^(−jkr)/r) |
| `peak_gain_dbi`, `peak_direction{theta_deg,phi_deg}` | máximo de la malla |
| `currents.midpoint_m`, `currents.moment_a_m{re,im}` | por elemento de la malla de Momwire (todos los hilos en orden): punto medio y momento de corriente I·dl (A·m) |
| `elapsed_s` | tiempo de cálculo de esa frecuencia |

## Pruebas de funcionamiento (`python -m tests.check_api`, CI en Ubuntu con aceleración C++)

Comprueban que la interfaz funciona; no son una validación científica exhaustiva. Contra la ruta de decks NEC-5 de Momwire
(mismo modelo físico) coinciden la impedancia y el patrón de un dipolo en espacio libre y de un dipolo enterrado
(BS2 152,43+j54,98 Ω; Razor2P 154,03+j58,56 Ω). El deck NEC-5 corta el hilo en el nodo de alimentación (dos hilos + unión) y
usa kernel extendido: el JSON lo declara igual (`junctions`, `extended_kernel`); con un hilo único BS2 da otra impedancia
(otro modelo, no un error). El forro aéreo equivale exactamente a un hilo de radio a′ = a(b/a)^((εr−1)/εr) más
L′ = μ0/2π·(1−1/εr)·ln(b/a) por metro (`distributed_rlc`) y reproduce 71,62+j33,50 Ω (BS2) / 70,69+j26,25 Ω (Razor2P);
enterrado el forro cambia la impedancia > 50 % y no equivale a a′+L′ (interviene la carga del suelo). Además: barrido,
ROE, patrones básicos, V invertida con unión (BS2 ≈ Razor2P), rechazo de entradas inválidas y completitud de la salida.

## Limitaciones

* Una fuente de tensión; sin redes TL/NT ni cargas concentradas. Razor2P exige fuente sobre un nudo, no admite uniones
  declaradas (detecta la geometría) y es de orden 1 en la malla (Momwire lo avisa en `advisories`).
* El patrón usa `pattern_fields`, interfaz interna fijada a 0.99.0.
* Pospuesto para etapas posteriores: otros solvers, comparaciones de velocidad, empaquetado portátil de Windows.
