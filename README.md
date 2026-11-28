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

## Uso sencillo en Windows (sin escribir comandos)

Ahora se incluyen dos archivos BAT para usuarios que prefieren utilizar el Explorador de Windows:

1. Descarga este repositorio mediante **Code > Download ZIP** y descomprímelo.
2. Si no tienes Python, instala **Python 3.12 de 64 bits** desde [python.org](https://www.python.org/downloads/windows/), incluyendo el lanzador `py`.
3. Haz doble clic en **`Instalar_momwire.bat`** una sola vez. Crea el entorno `.venv` en esta carpeta e instala `momwire==0.97.2` desde PyPI. Requiere Internet durante la instalación.
4. Haz doble clic en **`Ejecutar_momwire.bat`**. Aparecerá una ventana para elegir un archivo `.nec`, inicialmente situada en la carpeta de los BAT.
5. El motor oficial `momwire-nec2c.exe` recibe **el archivo NEC original, sin modificar ninguna tarjeta**. La salida se guarda junto a la antena como `nombre_momwire.out`. Puedes abrirla con el Bloc de notas.

Si momwire rechaza una instrucción o informa `ERROR:`, el lanzador muestra el problema y escribe `nombre_momwire_error.txt`. Si ya existe el archivo de salida, solicita confirmación antes de reemplazarlo. Los archivos `.nec` nunca se sobrescriben.

### Compatibilidad de tarjetas NEC-2

El lanzador **no implementa por su cuenta** los cálculos: entrega las tarjetas al intérprete de `momwire-nec2c`. Este motor reconoce un *subconjunto documentado* del dialecto NEC-2, con restricciones de campos y geometría. La aceptación de una tarjeta no garantiza compatibilidad con todas sus variantes ni equivalencia numérica con NEC-2.

| Tarjeta | Función | Precaución |
|---|---|---|
| `CM`, `CE`, `EN` | Comentarios y finalización | Formato NEC estándar, sujeto al lector |
| `GW`, `GE` | Geometría de conductores | Verificar radios, segmentos y conexiones |
| `EX` | Excitación | Verificar puerto y ubicación física de la fuente |
| `FR` | Frecuencia y barrido | Lo interpreta el motor; el BAT no lo descompone |
| `GN` | Terreno | Depende del tipo y de la formulación admitida |
| `LD` | Cargas y pérdidas | Depende del subtipo de carga |
| `RP` | Solicitud de patrón | La salida nativa puede contener datos; el BAT no produce gráficos 2D/3D |
| Otras tarjetas (`NT`, `TL`, `EK`, etc.) | Redes, líneas, opciones | Consultar compatibilidad y restricciones por tarjeta |

Consulta la lista normativa, con tarjetas admitidas, rechazadas y restricciones:
**[Gramática NEC-2 de momwire](https://momwire.dev/reference/deck-grammar-nec2/)**.
Consulta también la **[guía oficial de ejecución del motor](https://momwire.dev/reference/portal-usage/)**.

**Alcance:** este lanzador genera el archivo de salida nativo del motor. No garantiza gráficos 2D/3D, ni convierte todas las salidas en CSV, ni convierte tarjetas NEC no soportadas. La ejecución y el tratamiento físico de `GN`, `LD` o `RP` deben verificarse en la salida y documentación del motor.

