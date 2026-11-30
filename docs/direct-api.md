# API directa de Momwire (JSON → solvers de Momwire 0.99.0)

`momwire_api.py` entrega un modelo JSON a los solvers de Momwire sin pasar por ningún lector de dialecto NEC.
No reimplementa electromagnetismo: construye los mismos argumentos de constructor que usan los lectores de decks
de Momwire (`momwire.deck.BASES`), resuelve con `compute_impedance()` y calcula el patrón con
`momwire._far_readout.pattern_fields` (la misma ruta que imprime el RP de NEC-5/NEC-2). Lo que un solver no sirve
se rechaza con la frase de capacidades del propio Momwire; nada se ignora en silencio.

## Uso

```
python momwire_api.py --solver bs2 examples/api_dipole_jacket.json resultado.json
```

Solvers (`--solver`): `bs2`, `bs1`, `bs3` (B-spline grado 2/1/3), `hmatrix`, `arrayblock`, `sinusoidal`, `sg`
(sinusoidal Galerkin), `razor2p`, `pulse`. Sin aceleración C++ el programa se niega a correr salvo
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

## Formato de salida (`momwire-api-2`)

`results[]` por frecuencia: `frequency_mhz`, `r_ohm`, `x_ohm`, `swr`, `gain_dbi[theta][phi]`, `peak_gain_dbi`, `elapsed_s`;
más `theta_deg`, `phi_deg`, `solver`, `ground`, `momwire_version`, `accelerated`, `accelerator_variant`,
`reference_ohm`, `advisories` (avisos de Momwire, p. ej. la advertencia de orden 1 de Razor2P) y `elapsed_s`.
La ganancia es dBi sobre la potencia aceptada (no descuenta desadaptación); −200 dB marca ganancia nula.

## Validación (`python -m tests.check_api`)

Todas se ejecutan con aceleración C++ en CI (Ubuntu y Windows). Referencias “deck” = salida impresa por el
drop-in NEC-5 de Momwire para el mismo modelo físico.

* Dipolo en espacio libre y sobre suelo, y dipolo **enterrado** (z = −0,5 m, Sommerfeld 13/0,005): impedancia y patrón
  coinciden con la ruta de decks NEC-5 (BS2: 152,43+j54,98 Ω y −25,38/−25,67/−26,85 dBi; Razor2P: 154,03+j58,56 Ω).
  El deck NEC-5 corta el hilo en el nodo de alimentación (dos hilos + unión) y usa kernel extendido: el JSON lo declara
  igual (`junctions`, `extended_kernel`). Un hilo único sin kernel extendido da otra impedancia para BS2 (la base es C1
  a través del nudo): no es un error, es otro modelo. Razor2P no depende de ello.
* **Aislamiento aéreo**: el forro coincide *exactamente* con un hilo de radio a′ = a(b/a)^((εr−1)/εr) más una L′ serie
  = μ0/2π·(1−1/εr)·ln(b/a) por metro (`distributed_rlc`), y reproduce los valores de aceptación (BS2 71,62+j33,50 Ω;
  Razor2P 70,69+j26,25 Ω contra −41,04 j / −47,38 j sin forro).
* **Aislamiento enterrado**: el forro cambia la impedancia > 50 % (BS2 158→292 Ω, Razor2P 154→296 Ω). Allí NO equivale a
  a′ + L′: el forro entra además en el término de carga del suelo, que `LD 2` no puede reproducir.
* Barrido, ROE y patrones: reactancia monótona en el barrido de 40 m; ROE = (1+|Γ|)/(1−|Γ|); dipolo λ/2 = 2,11 dBi,
  nulo en el eje y simetría; monopolo λ/4 sobre PEC ≈ 5,17 dBi.
* Roster: bs1, bs2, bs3, hmatrix, arrayblock, sinusoidal, sg, razor2p resuelven el mismo dipolo; los de tipo Galerkin
  coinciden < 1 %. V invertida con unión: BS2, SG, sinusoidal y Razor2P dentro de 3 %.

## Capacidades y limitaciones efectivas

* Una fuente de tensión; sin redes TL/NT, cargas concentradas (`lumped_loads`) ni lectura de corrientes (se puede añadir
  `element_currents`; falta la validación numérica).
* `hmatrix` y `arrayblock` rechazan hilos enterrados; `pulse` rechaza pérdidas/forro; Razor2P no admite uniones declaradas
  ni fuentes fuera de los nudos, y sus resultados son de orden 1 en la malla (Momwire lo advierte).
* El patrón usa `pattern_fields`, interfaz interna fijada a 0.99.0 (se prueba contra la ruta de decks).
* La ganancia en suelo finito sobre el horizonte sigue el convenio de Momwire; por debajo del plano es 0.
* Sin Wine: Python 3.12 + ruedas con C++ de Momwire en Ubuntu y Windows. Windows: `PyInstaller --onedir`
  (artefacto `momwire-api-win64` del workflow); debe conservarse la carpeta.

## Velocidad (CI, 0.99.0 con aceleradores C++, dipolo de 22 segmentos sobre Sommerfeld, malla 19×37)

| ejecución | proceso completo | cálculo |
|---|---|---|
| API directa, BS2 (Ubuntu / Windows) | 0,51 s / 0,54 s | 18 ms / 21 ms |
| API directa, Razor2P (Ubuntu / Windows) | 0,51 s / 0,53 s | 16 ms / 19 ms |
| drop-in NEC-5 de Momwire (BS2 / Razor2P, Ubuntu) | 0,58 s / 0,58 s | – |

Casi todo el tiempo de un proceso nuevo es la importación de Momwire; el cálculo es de decenas de milisegundos. Para un
servicio, un proceso residente que importe una vez reduciría cada petición a ese cálculo (pendiente). Los ejecutables
nativos de Windows no corren en Ubuntu: la comparación contra ellos debe medirse en la máquina que los tenga
(`python -m tests.benchmark` mide el lado Python). La precisión frente a la ruta de decks NEC-5 es la de la tabla de
validación: coincidencia a ~1e-5 en impedancia y a las cifras impresas en patrón.
