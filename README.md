# momwire 0.97.2 con BS2: guía para Windows y Python

Este repositorio ofrece un ejemplo pequeño y reproducible para ejecutar el
solucionador **BS2** de [`momwire`](https://github.com/stevenmburns/momwire)
desde Python. No modifica ni redistribuye el motor: instala la versión
`0.97.2` desde PyPI y utiliza sus interfaces oficiales `momwire.deck` y
`BSplineSolver`.

## Requisitos

- Windows x64 (también puede adaptarse a macOS o Linux).
- Python de 64 bits, versión 3.10 o posterior. Se recomienda Python 3.12.
- Conexión a Internet durante la instalación de `momwire` y sus dependencias.

PyPI publica wheels de `momwire 0.97.2`, incluido Windows x64 para las
versiones compatibles de CPython. `pip` selecciona automáticamente el wheel
correspondiente a la instalación de Python.

## Instalación en Windows

Descarga este repositorio como ZIP desde GitHub y descomprímelo. Abre
PowerShell en la carpeta `momwire-python` y ejecuta:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si PowerShell indica que no encuentra `py -3.12`, instala Python 3.12 x64
desde [python.org](https://www.python.org/downloads/windows/) y vuelve a
ejecutar los comandos. También puedes sustituir `py -3.12` por `py -3.13` u
otra versión de Python compatible.

Comprueba la instalación:

```powershell
python -c "from importlib.metadata import version; print(version('momwire'))"
```

## Ejecutar el ejemplo BS2

Desde la carpeta raíz del repositorio:

```powershell
python .\examples\run_bs2.py
```

El script carga `examples/dipole_free.nec`, crea el solver con
`build_solver(..., basis="bs2")` y resuelve el puerto `EX` central. Para
usar otro deck NEC compatible:

```powershell
python .\examples\run_bs2.py C:\ruta\a\mi_antena.nec
```

La salida incluye la impedancia compleja y si el acelerador C++ de momwire se
cargó. Si muestra que no hay acelerador, el solver utiliza la implementación
Python más lenta; el script lo informa expresamente.

## Modelo incluido

`examples/dipole_free.nec` define un dipolo recto de 10 m, radio de hilo de
1 mm, 41 segmentos, alimentación central y frecuencia de 14,2 MHz en espacio
libre. Es un ejemplo de uso del API y no una referencia de validación ni una
afirmación de convergencia numérica.

El lector NEC de momwire admite un dialecto documentado, no todas las tarjetas
de todas las variantes NEC. Consulta la
[gramática del lector NEC-2](https://momwire.dev/reference/deck-grammar-nec2/)
antes de adaptar otros decks. Una tarjeta no compatible debe retirarse o
traducirse según esa documentación; no se ignora silenciosamente.

## Versión, fuente y licencias

- Distribución instalada: [`momwire 0.97.2` en PyPI](https://pypi.org/project/momwire/0.97.2/).
- Código upstream: [`stevenmburns/momwire`](https://github.com/stevenmburns/momwire).
- Commit de referencia de esta versión: [`1d2734e085f481ad10acf417aa7f89b34f54c224`](https://github.com/stevenmburns/momwire/commit/1d2734e085f481ad10acf417aa7f89b34f54c224).
- momwire declara licencia MIT; revisa el archivo `LICENSE` del proyecto
  original y los avisos de sus dependencias en sus distribuciones.
- Este repositorio contiene únicamente esta guía y el ejemplo de integración;
  momwire y sus dependencias se instalan desde PyPI bajo sus respectivas
  licencias.

## Qué hace BS2

`bs2` selecciona el `BSplineSolver` de Galerkin con funciones B-spline de
grado 2. Es una formulación MoM del proyecto momwire, distinta de la
discretización sinusoidal tradicional de NEC-2. No es el ejecutable oficial
NEC-2 ni NEC-5. Para comparaciones científicas, conserva las condiciones
físicas, verifica compatibilidad de las tarjetas y estudia convergencia de
malla; una ejecución del ejemplo por sí sola no demuestra precisión.

## Fuentes

- [Proyecto momwire](https://github.com/stevenmburns/momwire)
- [README upstream fijado al commit de referencia](https://github.com/stevenmburns/momwire/blob/1d2734e085f481ad10acf417aa7f89b34f54c224/README.md)
- [Distribuciones PyPI 0.97.2](https://pypi.org/project/momwire/0.97.2/)

