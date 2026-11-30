# Propuesta de formato JSON general de entrada y salida para Momwire

**Estado:** borrador v0.1.0. Especificación de referencia para desarrollo futuro; no describe un contrato ya implementado. Los ejemplos son ilustrativos y no son resultados de simulaciones verificadas.

## 1. Objetivo

Establecer un formato JSON general, extensible e independiente del motor electromagnético, que permita aprovechar progresivamente todas las capacidades de Momwire y facilite su integración con NEC2CG.

El formato no debe quedar limitado por NEC-2 ni por las funcionalidades actualmente expuestas en nuestra API.

El JSON de entrada describe el modelo electromagnético y los cálculos solicitados. El JSON de salida permite conservar impedancias, admitancias, corrientes complejas, momentos de corriente, ganancias, directividad, campos eléctricos y magnéticos, polarización, potencias, pérdidas, eficiencia, campos cercanos, parámetros multipuerto, convergencia, diagnósticos y resultados nativos.

No todas estas variables están expuestas por nuestra API ni necesariamente disponibles en todos los solvers.

## 2. Arquitectura

1. JSON común de entrada: descripción del problema electromagnético.
2. Adaptador del motor: interpretación del JSON y ejecución del solver.
3. Normalizador de salida: conversión de los resultados al formato común.

Inicialmente: Momwire BS2 y Razor2P, versión 0.99.0. Posteriormente: NEC-2, MININEC y otros motores.

- antenna-input: formato común de entrada.
- antenna-output: formato común de salida.
- momwire-api-3: formato actualmente utilizado por nuestra API directa.

Se propone comenzar con schema_version "0.1.0" y consolidar progresivamente la versión 1.0.0.

---

# PARTE I. JSON GENERAL DE ENTRADA

## 3. Estructura general

| Bloque | Descripción |
|---|---|
| schema | Identificación del formato |
| schema_version | Versión |
| metadata | Identificación del modelo |
| units | Unidades |
| geometry | Geometría física |
| materials | Propiedades electromagnéticas |
| ground | Modelo de suelo |
| discretization | Configuración numérica |
| ports | Puertos |
| excitations | Excitaciones |
| loads | Cargas |
| networks | Redes y líneas de transmisión |
| frequencies | Frecuencias solicitadas |
| analysis | Resultados solicitados |
| solver | Motor y configuración |
| extensions | Parámetros específicos |

## 4. Ejemplo general de entrada

Los parámetros son ilustrativos y no constituyen necesariamente un archivo ejecutable por momwire_api.py.

~~~json
{
  "schema": "antenna-input",
  "schema_version": "0.1.0",
  "metadata": {
    "model_id": "dipole-001",
    "name": "Horizontal dipole",
    "description": "Center-fed horizontal dipole",
    "author": "XQ2CG"
  },
  "units": {
    "length": "m",
    "frequency": "MHz",
    "angle": "deg",
    "voltage": "V",
    "current": "A",
    "impedance": "ohm",
    "conductivity": "S/m",
    "distributed_resistance": "ohm/m",
    "distributed_inductance": "H/m",
    "distributed_capacitance": "F/m",
    "distributed_conductance": "S/m"
  },
  "geometry": {
    "coordinate_system": "cartesian",
    "nodes": [
      {"id": "n1", "position": [-5.0, 0.0, 10.0]},
      {"id": "n2", "position": [0.0, 0.0, 10.0]},
      {"id": "n3", "position": [5.0, 0.0, 10.0]}
    ],
    "wires": [
      {
        "id": "w1",
        "nodes": ["n1", "n2"],
        "radius": 0.001,
        "material": "copper",
        "insulation": {
          "enabled": true, "radius": 0.002,
          "eps_r": 2.3, "loss_tangent": 0.001
        },
        "distributed_rlc": {
          "resistance": 0.0, "inductance": 0.0, "capacitance": 0.0
        }
      },
      {
        "id": "w2",
        "nodes": ["n2", "n3"],
        "radius": 0.001,
        "material": "copper",
        "insulation": {
          "enabled": true, "radius": 0.002,
          "eps_r": 2.3, "loss_tangent": 0.001
        },
        "distributed_rlc": {
          "resistance": 0.0, "inductance": 0.0, "capacitance": 0.0
        }
      }
    ],
    "junctions": [
      {
        "id": "j1", "node_id": "n2",
        "connections": [
          {"wire_id": "w1", "endpoint": "end"},
          {"wire_id": "w2", "endpoint": "start"}
        ]
      }
    ]
  },
  "materials": [
    {"id": "copper", "type": "conductor", "conductivity": 58000000.0}
  ],
  "ground": {
    "model": "sommerfeld", "surface_z": 0.0,
    "eps_r": 13.0, "conductivity": 0.005
  },
  "discretization": {
    "method": "fixed_elements",
    "default_elements_per_wire": 21,
    "wire_overrides": [
      {"wire_id": "w1", "elements": 21},
      {"wire_id": "w2", "elements": 21}
    ],
    "extended_kernel": true
  },
  "ports": [
    {
      "id": "p1",
      "location": {"type": "junction", "junction_id": "j1"},
      "orientation": {"positive_wire": "w2", "negative_wire": "w1"},
      "reference_impedance": {"real": 50.0, "imag": 0.0}
    }
  ],
  "excitations": [
    {
      "id": "src1", "type": "voltage", "port_id": "p1",
      "value": {"real": 1.0, "imag": 0.0},
      "phasor_amplitude": "peak"
    }
  ],
  "loads": [],
  "networks": [],
  "frequencies": {"type": "explicit", "values": [7.0, 10.0, 14.0, 18.0, 21.0, 28.0]},
  "analysis": {
    "impedance": true,
    "admittance": true,
    "currents": {
      "enabled": true,
      "nodal_currents": true,
      "element_current_moments": true,
      "element_average_currents": false
    },
    "radiation": {
      "enabled": true,
      "angular_grid": {
        "theta": {"type": "linear", "start": 0.0, "stop": 90.0, "step": 5.0},
        "phi": {"type": "linear", "start": 0.0, "stop": 355.0, "step": 5.0}
      },
      "gain_total": true, "gain_theta": true, "gain_phi": true,
      "directivity": false, "realized_gain": false
    },
    "far_field": {
      "enabled": true, "complex_components": true,
      "amplitude": true, "phase": true, "normalization": "native"
    },
    "polarization": {
      "enabled": true, "axial_ratio": true, "tilt_angle": true,
      "handedness": true, "circular_components": false
    },
    "power": {
      "enabled": true, "input_power": true, "accepted_power": true,
      "radiated_power": false, "conductor_losses": false,
      "dielectric_losses": false, "load_losses": false, "ground_losses": false,
      "radiation_efficiency": false, "total_efficiency": false
    },
    "near_field": {
      "enabled": false, "electric_field": true, "magnetic_field": true,
      "sampling": null
    },
    "multiport": {
      "enabled": false, "admittance_matrix": true,
      "impedance_matrix": true, "scattering_matrix": false
    },
    "diagnostics": {
      "enabled": true, "execution_time": true, "mesh_information": true,
      "solver_warnings": true, "matrix_condition": false, "numerical_residual": false
    },
    "convergence": {"enabled": false},
    "native_result": {"enabled": true}
  },
  "solver": {
    "engine": "momwire", "version": "0.99.0", "method": "razor2p",
    "acceleration": "cpp", "require_acceleration": true
  },
  "extensions": {}
}
~~~

## 5. Geometría física

Separar geometría y discretización. Cada conductor tiene un identificador único, una lista ordenada de nudos, radio y material. Se contemplan hilos rectos, polilíneas, conductores conectados o aislados, lazos, conductores aéreos y enterrados.

~~~json
{"id": "w3", "nodes": ["n4", "n5", "n6", "n7"], "radius": 0.001, "material": "copper"}
~~~

La longitud de un tramo recto es

$$
L=\sqrt{(x_2-x_1)^2+(y_2-y_1)^2+(z_2-z_1)^2}
$$

La longitud de una polilínea es la suma de sus tramos. Los cruces geométricos no implican automáticamente conectividad eléctrica; esta debe declararse.

## 6. Materiales

~~~json
{
  "materials": [
    {"id": "copper", "type": "conductor", "conductivity": 58000000.0},
    {"id": "aluminum", "type": "conductor", "conductivity": 35000000.0},
    {"id": "pec", "type": "perfect_conductor"}
  ]
}
~~~

No representar conductores perfectos mediante conductividades arbitrariamente altas o valores infinitos. Otras propiedades quedan reservadas para futuras ampliaciones con soporte conocido.

## 7. Aislamiento dieléctrico

~~~json
{
  "radius": 0.001,
  "insulation": {"enabled": true, "radius": 0.002, "eps_r": 2.3, "loss_tangent": 0.001}
}
~~~

El radio del aislamiento es exterior y debe superar el radio metálico. El espesor es la diferencia entre ambos. No sustituir automáticamente un hilo aislado por un hilo desnudo equivalente. La equivalencia observada para hilos aéreos no debe generalizarse a hilos enterrados.

## 8. Cargas distribuidas

~~~json
{"distributed_rlc": {"resistance": 0.1, "inductance": 0.000001, "capacitance": 0.0}}
~~~

Unidades propuestas: ohm/m, H/m y F/m. Documentar la interpretación nativa; no asumir que la capacitancia representa necesariamente una admitancia en paralelo. Las configuraciones no soportadas deben indicarse.

## 9. Discretización

Métodos objetivo: fixed_elements, target_length, wavelength_fraction y automatic.

~~~json
{
  "discretization": {
    "method": "wavelength_fraction", "maximum_fraction": 0.05,
    "reference_frequency": "highest_requested", "extended_kernel": true
  }
}
~~~

La longitud de onda en espacio libre es

$$
\lambda=\frac{c}{f}
$$

y la longitud máxima de elemento puede expresarse como

$$
\Delta l_{\max}=\alpha\lambda
$$

No asumir que todos los solvers tienen la misma definición de elemento, segmento, nudo o función de base. Registrar la discretización efectiva.

## 10. Uniones eléctricas

~~~json
{
  "junctions": [
    {
      "id": "j1", "node_id": "n2",
      "connections": [
        {"wire_id": "w1", "endpoint": "end"},
        {"wire_id": "w2", "endpoint": "start"}
      ]
    }
  ]
}
~~~

En BS2, dividir un conductor en el punto de alimentación puede alterar la impedancia por diferencias de representación numérica. Registrar divisiones y uniones creadas y conservar la geometría original.

## 11. Puertos y excitaciones

Separar los puertos de las excitaciones. Posiciones alternativas:

~~~json
{"type": "node", "node_id": "n2"}
~~~

~~~json
{"type": "wire_fraction", "wire_id": "w1", "fraction": 0.5}
~~~

~~~json
{"type": "wire_arclength", "wire_id": "w1", "arclength": 2.5}
~~~

~~~json
{"type": "junction", "junction_id": "j1"}
~~~

La fracción está entre 0 y 1. La longitud de arco se mide desde el inicio del conductor en las unidades declaradas. La orientación y polaridad del puerto deben ser inequívocas.

~~~json
{
  "id": "p1",
  "location": {"type": "junction", "junction_id": "j1"},
  "orientation": {"positive_wire": "w2", "negative_wire": "w1"},
  "reference_impedance": {"real": 50.0, "imag": 0.0}
}
~~~

~~~json
{
  "id": "src1", "type": "voltage", "port_id": "p1",
  "value": {"real": 1.0, "imag": 0.0}, "phasor_amplitude": "peak"
}
~~~

Razor2P requiere una fuente sobre un nudo apropiado. El adaptador debe registrar la representación necesaria o rechazar la configuración, sin desplazar silenciosamente la fuente.

## 12. Cargas concentradas (reservado)

~~~json
{
  "loads": [
    {
      "id": "load1", "type": "impedance",
      "location": {"type": "wire_fraction", "wire_id": "w1", "fraction": 0.75},
      "impedance": {"real": 10.0, "imag": 25.0}
    }
  ]
}
~~~

El esquema objetivo contempla resistencias, inductancias, capacitancias, impedancias, circuitos RLC y dependencia con la frecuencia. No implica soporte actual. No ignorar cargas solicitadas.

## 13. Redes eléctricas (reservado)

~~~json
{
  "networks": [
    {
      "id": "tl1", "type": "transmission_line",
      "from_port": "p1", "to_port": "p2",
      "characteristic_impedance": {"real": 450.0, "imag": 0.0},
      "length": 10.0, "velocity_factor": 0.95,
      "attenuation": {"value": 0.01, "unit": "dB/m"}
    }
  ]
}
~~~

Distinguir redes integradas en la solución, redes calculadas externamente y estructuras físicas radiantes. Una línea ideal no equivale necesariamente a una escalerilla física. Este bloque queda reservado.

## 14. Suelo

| Identificador | Modelo |
|---|---|
| free | Espacio libre |
| pec | Suelo perfectamente conductor |
| reflection | Coeficientes de reflexión |
| sommerfeld | Integrales de Sommerfeld |

~~~json
{"ground": {"model": "free"}}
~~~
~~~json
{"ground": {"model": "pec", "surface_z": 0.0}}
~~~
~~~json
{"ground": {"model": "reflection", "surface_z": 0.0, "eps_r": 13.0, "conductivity": 0.005}}
~~~
~~~json
{"ground": {"model": "sommerfeld", "surface_z": 0.0, "eps_r": 13.0, "conductivity": 0.005}}
~~~

No utilizar sommerfeld_norton como identificador nativo de Momwire. Las equivalencias con otros motores no implican idénticas aproximaciones físicas.

Los conductores enterrados se describen mediante su posición física respecto de la superficie. Por ejemplo, z = -0.5 m para una superficie z = 0. No desplazarlos hacia la superficie para ejecutar una simulación.

## 15. Frecuencias

~~~json
{"type": "single", "value": 14.2}
~~~
~~~json
{"type": "explicit", "values": [3.5, 7.0, 14.0, 21.0, 28.0]}
~~~
~~~json
{"type": "linear", "start": 3.0, "stop": 30.0, "count": 55}
~~~
~~~json
{"type": "linear", "start": 3.0, "stop": 30.0, "step": 0.5}
~~~
~~~json
{"type": "logarithmic", "start": 3.0, "stop": 30.0, "count": 50}
~~~

Expandir los barridos a listas explícitas para utilizar las mismas frecuencias en los distintos motores.

## 16. Mallas angulares

~~~json
{
  "angular_grid": {
    "theta": {"type": "explicit", "values": [0, 15, 30, 45, 60, 75, 90]},
    "phi": {"type": "explicit", "values": [0, 90, 180, 270]}
  }
}
~~~
~~~json
{
  "angular_grid": {
    "theta": {"type": "linear", "start": 0, "stop": 180, "step": 5},
    "phi": {"type": "linear", "start": 0, "stop": 355, "step": 5}
  }
}
~~~

Theta se mide desde +Z; phi desde +X hacia +Y. La elevación es 90 grados menos theta. El dominio angular depende del suelo. Las comparaciones en NEC2CG deben utilizar frecuencias, propiedades de suelo y mallas equivalentes a FR, GN y RP.

## 17. Campos cercanos

~~~json
{
  "near_field": {
    "enabled": true, "electric_field": true, "magnetic_field": true,
    "sampling": {"type": "points", "points": [[0,0,1], [1,0,1], [2,0,1]]}
  }
}
~~~
~~~json
{
  "near_field": {
    "enabled": true, "electric_field": true, "magnetic_field": true,
    "sampling": {
      "type": "cartesian_grid",
      "x": {"start": -10, "stop": 10, "step": 1},
      "y": {"start": -10, "stop": 10, "step": 1},
      "z": {"start": 1, "stop": 5, "step": 1}
    }
  }
}
~~~

Momwire dispone de campos cercanos, aún no expuestos completamente en nuestra API. Las componentes y configuraciones específicas dependen del solver. Identificar puntos sobre conductores o singularidades.

## 18. Solver

~~~json
{
  "solver": {
    "engine": "momwire", "version": "0.99.0", "method": "razor2p",
    "acceleration": "cpp", "require_acceleration": true
  },
  "extensions": {"momwire": {}}
}
~~~

Métodos iniciales: bs2 y razor2p. Registrar la versión y aceleración utilizadas. No sustituir silenciosamente un solver por otro.

---

# PARTE II. JSON GENERAL DE SALIDA

## 19. Estructura general

| Bloque | Descripción |
|---|---|
| schema, schema_version | Formato y versión |
| metadata | Identificación de la simulación |
| status | Estado general |
| engine | Motor y solver efectivos |
| units | Unidades |
| conventions | Convenciones electromagnéticas |
| capabilities | Capacidades del motor, solver y API |
| model | Geometría original y efectiva |
| discretization | Discretización efectiva |
| results | Resultados por frecuencia y excitación |
| diagnostics | Diagnóstico general |
| native_result | Resultados originales |
| extensions | Información específica |

Las matrices multipuerto se almacenan por frecuencia; los resultados de excitaciones particulares, dentro de excitation_cases.

## 20. Ejemplo general de salida

Ejemplo ilustrativo, no resultado real de Momwire. Las muestras son parciales.

~~~json
{
  "schema": "antenna-output",
  "schema_version": "0.1.0",
  "metadata": {
    "simulation_id": "simulation-example-001", "model_id": "dipole-001",
    "illustrative": true, "adapter_version": "0.1.0", "normalizer_version": "0.1.0"
  },
  "status": {"state": "completed_with_limitations", "message": "Illustrative output structure"},
  "engine": {
    "name": "momwire", "version": "0.99.0", "solver": "razor2p",
    "acceleration": "cpp", "accelerated": true
  },
  "units": {
    "length": "m", "frequency": "MHz", "angle": "deg",
    "impedance": "ohm", "admittance": "S", "voltage": "V", "current": "A",
    "current_moment": "A*m", "power": "W", "gain": "dBi", "directivity": "dBi",
    "return_loss": "dB", "axial_ratio": "dimensionless", "efficiency": "dimensionless",
    "electric_field": "V/m", "magnetic_field": "A/m", "far_field_amplitude": null,
    "execution_time": "s"
  },
  "conventions": {
    "coordinate_system": "cartesian", "angular_system": "spherical",
    "theta_reference": "positive_z", "phi_reference": "positive_x_toward_positive_y",
    "phasor_time_dependence": null, "phasor_amplitude": "peak",
    "phase_reference": "excitation", "gain_reference": "isotropic",
    "gain_power_reference": "accepted_power", "far_field_normalization": "asymptotic",
    "port_current_direction": "into_antenna"
  },
  "capabilities": {
    "engine_version": "0.99.0", "solver": "razor2p",
    "features": {
      "impedance": {"engine": "supported", "solver": "supported", "api": "implemented"},
      "current_moments": {"engine": "supported", "solver": "supported", "api": "implemented"},
      "nodal_currents": {"engine": "supported", "solver": "supported", "api": "not_implemented"},
      "far_field": {"engine": "supported", "solver": "supported", "api": "implemented"},
      "polarization": {"engine": "supported", "solver": "unknown", "api": "not_implemented"},
      "near_field": {"engine": "supported", "solver": "unknown", "api": "not_implemented"},
      "multiport_admittance": {"engine": "supported", "solver": "unknown", "api": "not_implemented"},
      "radiated_power": {"engine": "derivable", "solver": "derivable", "api": "not_implemented"},
      "ground_losses": {"engine": "unknown", "solver": "unknown", "api": "not_implemented"}
    }
  },
  "model": {
    "original_geometry": {
      "nodes": [
        {"id": "n1", "position": [-5.0, 0.0, 10.0]},
        {"id": "n2", "position": [0.0, 0.0, 10.0]},
        {"id": "n3", "position": [5.0, 0.0, 10.0]}
      ],
      "wires": [
        {"id": "w1", "nodes": ["n1", "n2"], "radius": 0.001},
        {"id": "w2", "nodes": ["n2", "n3"], "radius": 0.001}
      ]
    },
    "effective_geometry": {"same_as_original": true},
    "ground": {"model": "sommerfeld", "surface_z": 0.0, "eps_r": 13.0, "conductivity": 0.005},
    "transformations": []
  },
  "discretization": {
    "method": "fixed_elements", "extended_kernel": true,
    "number_of_wires": 2, "number_of_elements": 42,
    "number_of_nodes": null, "number_of_unknowns": null,
    "wires": [{"wire_id": "w1", "elements": 21}, {"wire_id": "w2", "elements": 21}]
  },
  "results": [
    {
      "frequency": 14.0, "status": "completed_with_limitations",
      "multiport": {
        "port_order": ["p1"], "admittance_matrix": null,
        "impedance_matrix": null, "scattering_matrix": null
      },
      "excitation_cases": [
        {
          "case_id": "case1", "excitation_ids": ["src1"],
          "availability": {
            "impedance": {"status": "computed"},
            "admittance": {"status": "derived", "method": "inverse_impedance"},
            "port_current": {"status": "computed"},
            "current_moments": {"status": "computed"},
            "nodal_currents": {"status": "not_implemented"},
            "gain_total": {"status": "computed"},
            "far_field": {"status": "computed", "normalization": "asymptotic"},
            "polarization": {"status": "not_implemented"},
            "input_power": {"status": "computed"},
            "radiated_power": {"status": "not_requested"},
            "ground_losses": {"status": "not_requested"},
            "radiation_efficiency": {"status": "not_requested"},
            "near_field": {"status": "not_requested"}
          },
          "impedance": [
            {
              "port_id": "p1",
              "value": {"real": 50.0, "imag": 0.0},
              "admittance": {"real": 0.02, "imag": 0.0},
              "reference_impedance": {"real": 50.0, "imag": 0.0},
              "reflection_coefficient": {"real": 0.0, "imag": 0.0},
              "reflection_magnitude": 0.0, "swr": 1.0,
              "return_loss": {"value": null, "value_state": "positive_infinity"}
            }
          ],
          "ports": [
            {
              "port_id": "p1", "voltage": {"real": 1.0, "imag": 0.0},
              "current": {"real": 0.02, "imag": 0.0}, "accepted_power": 0.01
            }
          ],
          "currents": {
            "nodal_currents": null,
            "element_current_moments": [
              {
                "element_id": "w1-e1", "wire_id": "w1",
                "start_position": [-5.0, 0.0, 10.0],
                "end_position": [-4.76190476, 0.0, 10.0],
                "length": 0.23809524, "orientation": [1.0, 0.0, 0.0],
                "moment": {"real": 0.001, "imag": 0.0002}
              }
            ],
            "element_average_currents": null
          },
          "radiation": {
            "grid": {
              "theta": [0.0, 90.0], "phi": [0.0, 90.0],
              "ordering": "explicit_samples", "complete": false
            },
            "maximum": {"gain_total": 2.15, "theta": 90.0, "phi": 90.0, "scope": "sampled_grid"},
            "samples": [
              {
                "theta": 90.0, "phi": 90.0, "gain_total": 2.15,
                "gain_theta": null, "gain_phi": 2.15,
                "directivity": null, "realized_gain": null
              }
            ]
          },
          "far_field": {
            "normalization": "asymptotic", "amplitude_unit": null,
            "phase_reference": "excitation",
            "samples": [
              {
                "theta": 90.0, "phi": 90.0,
                "e_theta": {"real": 0.0, "imag": 0.0},
                "e_phi": {"real": 1.0, "imag": 0.0}
              }
            ]
          },
          "polarization": {"samples": null},
          "power": {
            "input_power": 0.01, "accepted_power": 0.01,
            "incident_power": null, "reflected_power": null, "radiated_power": null,
            "conductor_losses": null, "dielectric_losses": null, "load_losses": null,
            "ground_losses": null, "radiation_efficiency": null, "total_efficiency": null,
            "energy_balance_residual": null
          },
          "near_field": {"samples": null},
          "diagnostics": {
            "execution_time": null, "matrix_condition_number": null,
            "numerical_residual": null, "convergence": null, "warnings": []
          }
        }
      ],
      "availability": {"multiport": {"status": "not_requested"}}
    }
  ],
  "diagnostics": {"warnings": [], "errors": [], "total_execution_time": null},
  "native_result": {"format": "momwire-api-3", "storage": "inline", "data": null},
  "extensions": {}
}
~~~

En una salida real deben conservarse todas las muestras calculadas, salvo reducción explícitamente solicitada. complete: false identifica una malla parcial.

## 21. Números complejos

~~~json
{"real": 50.0, "imag": 25.0}
~~~

Conservar ambos componentes con la precisión original. Magnitud y fase son opcionales.

$$
z=x+jy,\quad |z|=\sqrt{x^2+y^2},\quad \phi=\mathrm{atan2}(y,x)
$$

## 22. Impedancia y admitancia

$$
Z=R+jX,\qquad Y=G+jB=\frac{1}{Z}
$$

Para un puerto con referencia real positiva:

$$
\Gamma=\frac{Z-Z_0}{Z+Z_0}
$$

$$
\mathrm{SWR}=\frac{1+|\Gamma|}{1-|\Gamma|}
$$

$$
\mathrm{RL}=-20\log_{10}|\Gamma|
$$

La admitancia invertida y otros cálculos externos son derived. Para referencias complejas se necesita una convención apropiada de ondas y potencia.

## 23. Corrientes

Separar corrientes nodales (A) y momentos de corriente por elemento (A·m).

~~~json
{
  "nodal_currents": [
    {"node_id": "mesh-n12", "wire_id": "w1", "position": [-2.5,0,10],
     "current": {"real": 0.015, "imag": -0.003}}
  ],
  "element_current_moments": [
    {"element_id": "w1-e12", "wire_id": "w1", "length": 0.25,
     "moment": {"real": 0.003, "imag": -0.0005}, "orientation": [1,0,0]}
  ],
  "element_average_currents": [
    {"element_id": "w1-e12", "current": {"real": 0.012, "imag": -0.002},
     "method": "current_moment_divided_by_element_length", "status": "derived"}
  ]
}
~~~

Conservar la rama y orientación en las uniones. Si el momento corresponde a la integral longitudinal:

$$
M_I=\int_{l_1}^{l_2}I(l)\,dl,\qquad I_{\mathrm{media}}=\frac{M_I}{\Delta l}
$$

La corriente media no es necesariamente la corriente en el centro. Conservar el dato nativo.

## 24. Ganancias y patrones

Conservar ganancia total, componentes theta y phi, vertical y horizontal cuando corresponda, directividad, ganancia realizada, máximo y dirección.

~~~json
{
  "radiation": {
    "samples": [
      {"theta": 60, "phi": 90, "gain_total": 5.1244, "gain_theta": 3.0,
       "gain_phi": 1.0, "gain_vertical": null, "gain_horizontal": null,
       "directivity": null, "realized_gain": null}
    ]
  }
}
~~~

La suma se realiza en escala lineal:

$$
G_{\mathrm{total}}=G_\theta+G_\phi
$$

$$
G_{\mathrm{total,dBi}}=10\log_{10}
\left(10^{G_{\theta,\mathrm{dBi}}/10}+10^{G_{\phi,\mathrm{dBi}}/10}\right)
$$

Distinguir directividad (potencia radiada), ganancia de antena (potencia aceptada), ganancia realizada (desadaptación) y ganancia del sistema (posibles pérdidas adicionales de líneas y adaptación).

$$
G_{\mathrm{realizada}}=G_{\mathrm{antena}}(1-|\Gamma|^2)
$$

Esta expresión usa ganancias lineales y una referencia real de un puerto. Un máximo de la malla angular no es necesariamente el máximo global.

## 25. Campos lejanos

pattern_fields entrega amplitudes asintóticas complejas, sin el factor de propagación.

~~~json
{
  "far_field": {
    "normalization": "asymptotic", "amplitude_unit": null,
    "native_function": "pattern_fields",
    "samples": [
      {"theta": 45, "phi": 90,
       "e_theta": {"real": 0.8, "imag": 0.3},
       "e_phi": {"real": 0.1, "imag": -0.2}}
    ]
  }
}
~~~

Para la convención temporal correspondiente:

$$
\mathbf{E}(r,\theta,\phi)\sim\frac{e^{-jkr}}{r}\mathbf{F}(\theta,\phi)
$$

$$
k=\frac{2\pi}{\lambda}
$$

No identificar automáticamente las amplitudes asintóticas como V/m a una distancia arbitraria. Conservar las amplitudes nativas, la referencia de fase y la normalización. No asignar unidades no conocidas.

## 26. Polarización

~~~json
{
  "polarization": {
    "samples": [
      {
        "theta": 45, "phi": 90,
        "axial_ratio": {"value": 1.5, "value_state": "finite"},
        "axial_ratio_db": 3.521825, "tilt_angle": 25,
        "handedness": "right", "type": "elliptical",
        "circular_components": {"right": null, "left": null}
      }
    ]
  }
}
~~~

$$
\mathrm{AR}=\frac{E_{\mathrm{major}}}{E_{\mathrm{minor}}},\qquad
\mathrm{AR}_{\mathrm{dB}}=20\log_{10}(\mathrm{AR})
$$

Circular ideal: 1. Elíptica: mayor que 1 y finita. Lineal ideal: infinita. Campo nulo: indefinida.

Documentar la convención de sentido de giro, observación y fase temporal. Los resultados nativos son computed cuando se exponen, derived si se calculan externamente y not_implemented mientras no se expongan.

## 27. Potencias, pérdidas y eficiencia

~~~json
{
  "power": {
    "input_power": null, "accepted_power": null, "incident_power": null,
    "reflected_power": null, "radiated_power": null, "conductor_losses": null,
    "dielectric_losses": null, "load_losses": null, "ground_losses": null,
    "radiation_efficiency": null, "total_efficiency": null,
    "energy_balance_residual": null
  }
}
~~~

Potencia aceptada para amplitudes máximas:

$$
P_{\mathrm{accepted}}=\frac{1}{2}\mathrm{Re}(VI^*)
$$

Para RMS:

$$
P_{\mathrm{accepted}}=\mathrm{Re}(VI^*)
$$

La potencia nativa es computed. No identificar input_power y accepted_power como equivalentes sin conocer su definición.

En espacio libre:

$$
P_{\mathrm{rad}}=\int_0^{2\pi}\int_0^\pi U(\theta,\phi)\sin\theta\,d\theta\,d\phi
$$

La potencia integrada es derived. Con suelo, el dominio y la interpretación deben ser apropiados. No usar una malla parcial como integración total sin justificación.

Distinguir pérdidas óhmicas, dieléctricas, en cargas, redes y suelo. No atribuir automáticamente al suelo la diferencia entre potencia aceptada y radiada. Mantener ground_losses no disponible hasta que exista un método justificado.

$$
\eta_{\mathrm{rad}}=\frac{P_{\mathrm{rad}}}{P_{\mathrm{accepted}}}
$$

$$
\eta_{\mathrm{total}}=\eta_{\mathrm{rad}}(1-|\Gamma|^2)
$$

La segunda expresión corresponde a un puerto con referencia real. Almacenar eficiencias como fracciones adimensionales. No corregir silenciosamente valores inconsistentes.

## 28. Campos cercanos

~~~json
{
  "near_field": {
    "coordinate_system": "cartesian",
    "samples": [
      {
        "position": [1,2,3],
        "electric_field": {
          "x": {"real": 0.1, "imag": 0.02},
          "y": {"real": 0.2, "imag": -0.01},
          "z": {"real": 0.3, "imag": 0.05}
        },
        "magnetic_field": {"x": null, "y": null, "z": null}
      }
    ]
  }
}
~~~

$$
\mathbf{E}=(E_x,E_y,E_z),\qquad \mathbf{H}=(H_x,H_y,H_z)
$$

$$
|\mathbf{E}|=\sqrt{|E_x|^2+|E_y|^2+|E_z|^2}
$$

Conservar las componentes complejas como resultado principal y no reconstruir componentes ausentes mediante aproximaciones no documentadas.

## 29. Multipuerto

Momwire dispone de compute_port_solution para obtener la matriz de admitancias.

~~~json
{
  "multiport": {
    "port_order": ["p1", "p2"],
    "admittance_matrix": [
      [{"real": 0.02, "imag": 0.001}, {"real": 0.003, "imag": -0.002}],
      [{"real": 0.003, "imag": -0.002}, {"real": 0.018, "imag": 0.002}]
    ],
    "impedance_matrix": null, "scattering_matrix": null,
    "reference_impedances": [{"real": 50, "imag": 0}, {"real": 50, "imag": 0}],
    "matrix_condition_number": null
  }
}
~~~

$$
\mathbf{I}=\mathbf{Y}\mathbf{V},\qquad \mathbf{Z}=\mathbf{Y}^{-1}
$$

Para referencias iguales, reales y positivas:

$$
\mathbf{S}=(\mathbf{Z}-Z_0\mathbf{I})(\mathbf{Z}+Z_0\mathbf{I})^{-1}
$$

Y nativa es computed; Z invertida es derived. Conservar el orden de los puertos y no ocultar singularidades ni mal condicionamiento.

## 30. Convergencia (reservado)

~~~json
{
  "convergence": {
    "type": "mesh_refinement", "status": "not_evaluated",
    "runs": [], "criteria": null, "converged": null
  }
}
~~~

La convergencia no equivale al término exitoso del solver. Un indicador futuro posible:

$$
\delta_Z=\frac{|Z_n-Z_{n-1}|}{|Z_n|}
$$

Puede haber convergencia respecto de una magnitud y no de otra. Este bloque no implica realizar estudios de convergencia ahora.

## 31. Diagnósticos

~~~json
{
  "diagnostics": {
    "execution_time": 2.31, "number_of_wires": 2, "number_of_elements": 42,
    "number_of_nodes": null, "number_of_unknowns": null,
    "matrix_condition_number": null, "numerical_residual": null,
    "warnings": [
      {"code": "SOURCE_NODE_REQUIRED", "message": "Source must be placed at a solver node.", "severity": "warning"}
    ],
    "errors": []
  }
}
~~~

Distinguir advertencias geométricas, numéricas, electromagnéticas, de interpretación, limitaciones del solver/API y errores de ejecución o normalización. No inventar métricas.

---

# PARTE III. CAPACIDADES, DISPONIBILIDAD Y TRAZABILIDAD

## 32. Capabilities

Distinguir motor, solver/configuración e interfaz.

~~~json
{
  "capabilities": {
    "engine_version": "0.99.0", "solver": "bs2",
    "features": {
      "polarization": {"engine": "supported", "solver": "supported", "api": "not_implemented"},
      "radiated_power": {"engine": "derivable", "solver": "derivable", "api": "not_implemented"},
      "ground_losses": {"engine": "unknown", "solver": "unknown", "api": "not_implemented"}
    }
  }
}
~~~

| Estado | Significado |
|---|---|
| supported | Capacidad nativa conocida |
| implemented | Implementada en nuestra API |
| derivable | Derivable mediante método justificado |
| not_implemented | Disponible o viable, pero no implementada |
| unsupported | No soportada |
| conditional | Depende de condiciones |
| unknown | Disponibilidad no conocida |

## 33. Availability

Describe el resultado concreto de una simulación.

| Estado | Significado |
|---|---|
| computed | Calculado directamente y expuesto |
| derived | Obtenido mediante transformación documentada |
| not_implemented | Disponible o viable, pero aún no expuesto |
| unsupported | No disponible para el motor o configuración |
| not_requested | No solicitado |
| failed | Solicitado, pero falló |
| unknown | Disponibilidad o procedencia desconocida |

~~~json
{
  "availability": {
    "impedance": {"status": "computed"},
    "admittance": {"status": "derived", "method": "inverse_impedance"},
    "polarization": {"status": "not_implemented", "reason": "Native capability not yet exposed."},
    "near_field": {"status": "not_requested"},
    "ground_losses": {"status": "unsupported", "reason": "No justified calculation method for this configuration."}
  }
}
~~~

Renombrar o reorganizar datos no convierte un resultado nativo en derivado. La disponibilidad debe tener suficiente granularidad para distinguir componentes.

## 34. Capacidades iniciales informadas

Referencia inicial basada en la información disponible para Momwire 0.99.0 y nuestra API, no certificación de todos los solvers y configuraciones.

| Capacidad | Momwire | API actual |
|---|---|---|
| Hilos, polilíneas y uniones | Disponible | Implementada |
| Conductividad | Disponible | Implementada |
| Recubrimiento dieléctrico | Disponible | Implementada |
| RLC distribuido | Disponible | Implementada |
| Kernel extendido | Disponible | Implementada |
| Suelo free, pec, reflection, sommerfeld | Disponible | Implementada |
| Hilos enterrados | Disponible | Implementada |
| Barridos y mallas angulares | Disponible | Implementada |
| Impedancia compleja | Disponible | Implementada |
| Admitancia | Disponible o derivable | Pendiente de exposición explícita |
| ROE, reflexión, pérdida de retorno | Derivable | Implementada |
| Corriente de alimentación | Disponible | Implementada |
| Corrientes nodales | Disponible | Pendiente |
| Momentos de corriente | Disponible | Implementada |
| Ganancia total y por componentes | Disponible | Implementada |
| Dirección de máximo | Disponible a partir del patrón | Implementada |
| Campos lejanos complejos | Disponible | Implementada |
| Relación axial, inclinación y sentido | Disponible | Pendiente |
| Campos cercanos | Disponible | Pendiente |
| Matriz Y multipuerto | Disponible | Pendiente |
| Matriz Z multipuerto | Derivable | Pendiente |
| Matriz S | Derivable bajo condiciones apropiadas | Pendiente |
| Potencia de entrada | Disponible | Implementada |
| Potencia radiada | Derivable mediante integración | Pendiente |
| Pérdidas en conductores y dieléctricas | Disponibilidad específica desconocida | Pendiente |
| Pérdidas en suelo | Método directo no conocido | Pendiente |
| Eficiencia y ganancia realizada | Derivable bajo condiciones apropiadas | Pendiente |
| Convergencia de discretización | Requiere simulaciones adicionales | Pendiente |
| Diagnósticos avanzados | Disponibilidad específica desconocida | Parcial |
| Cargas concentradas y redes | Disponibilidad desconocida | Pendiente |

## 35. Valores ausentes e infinitos

JSON no admite NaN ni Infinity como números. No sustituir un dato desconocido por cero.

~~~json
{"return_loss": {"value": null, "value_state": "positive_infinity"}}
~~~
~~~json
{"gain_theta": {"value": null, "value_state": "negative_infinity"}}
~~~
~~~json
{"axial_ratio": {"value": null, "value_state": "undefined"}}
~~~

Estados numéricos: finite, positive_infinity, negative_infinity, undefined, unavailable. Mantener un tipo consistente por campo en la futura definición formal.

## 36. Resultados nativos

~~~json
{"native_result": {"format": "momwire-api-3", "storage": "inline", "data": {}}}
~~~
~~~json
{"native_result": {"format": "momwire-api-3", "storage": "external", "file": "native_result.json"}}
~~~

Conservar la salida completa original para evitar pérdida de información y permitir reinterpretación futura sin repetir simulaciones.

## 37. Transformaciones

~~~json
{
  "transformations": [
    {
      "type": "wire_split", "original_wire": "w1",
      "generated_wires": ["w1-a", "w1-b"], "generated_node": "feed-node-1",
      "generated_junction": "junction-1", "reason": "Source placement at solver node",
      "physical_geometry_changed": false, "numerical_representation_changed": true
    },
    {"type": "extended_kernel", "enabled": true, "reason": "Requested numerical configuration"}
  ]
}
~~~

Distinguir cambios físicos y numéricos, conversiones de unidades, expansión de barridos, reorganización y creación de nudos y uniones.

---

# PARTE IV. IMPLEMENTACIÓN FUTURA

## 38. Consistencia del formato de entrada

Identificadores únicos, referencias válidas, coordenadas finitas, longitudes y radios positivos, frecuencias positivas, aislamiento exterior al metal, fracciones entre cero y uno, posiciones compatibles y opciones reconocidas. La propuesta reserva estos criterios de consistencia; no exige añadir validaciones ni pruebas ahora.

## 39. Consistencia del formato de salida

Relacionar frecuencias, excitaciones, conductores, unidades, convenciones, muestras, resultados nativos y estados de disponibilidad. No corregir silenciosamente los resultados originales. No se solicita implementar comprobaciones adicionales.

## 40. Funcionalidades no soportadas

No ignorar silenciosamente características físicas que modificarían la solución: cargas, aislamiento, conexiones, fuentes, redes o suelo. Si falta solamente un resultado de salida, se podrán entregar los resultados disponibles e indicar la limitación.

## 41. Etapas orientativas (no autorizan cambios de código)

1. Esquemas comunes, adaptador de entrada y normalizador de momwire-api-3, reutilizando resultados existentes, capacidades, disponibilidad, convenciones y trazabilidad.
2. Exposición progresiva de admitancias, corrientes nodales, polarización, campos cercanos, multipuerto, potencias, eficiencias y diagnósticos.
3. Integración con nec2cg-exec, jsonspec y visualización, conservando condiciones físicas equivalentes, frecuencias y mallas angulares.
4. Ampliaciones a MININEC y otros motores y consolidación de los esquemas.

Estas etapas son una referencia, no una instrucción de implementación inmediata.

## 42. Conclusión

El objetivo es un contrato común y extensible que no limite Momwire a NEC-2. Conservar geometría, discretización, datos originales, unidades y convenciones; distinguir resultados nativos de derivados y capacidades del motor de las de la API. Los campos y ejemplos son propuestas, no una reproducción literal de la API interna.

Esta publicación es exclusivamente documental: no introduce funcionalidades, pruebas, validaciones científicas, comprobaciones de binarios ni requisitos de ejecución adicionales.
