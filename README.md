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

## Instalación automática en Windows (un solo BAT)

1. Descarga **[`momwire-python-win64.zip`](https://github.com/sergiozxp/momwire-python/releases/tag/v1.0-win64)** desde **Releases → Assets** y descomprímelo. El archivo `Instalar_momwire.bat` queda directamente en la carpeta extraída.
2. **[1/3] Python:** el instalador busca una versión compatible de **64 bits** (3.10 a 3.13), muestra su versión completa y ruta, e indica si la reutiliza sin modificarla. Si ya existe `.venv`, informa el Python de ese entorno.
3. Si no encuentra Python compatible, lo informa y **pregunta si autorizas** descargar e instalar Python 3.12.10 desde el servidor oficial (`python.org`). Verifica la firma digital válida de **Python Software Foundation** antes de instalarlo, solo para tu usuario.
4. **[2/3] Entorno .venv**: crea o reutiliza el entorno Python de esta carpeta. **[3/3] momwire**: instala `momwire==0.97.2` desde PyPI, verifica su presencia, muestra la versión instalada y termina correctamente. **Para simular una antena, haz doble clic en `Ejecutar_momwire.bat`**.
5. En futuras ejecuciones, basta con abrir **`Ejecutar_momwire.bat`** para seleccionar una antena.

Necesitas Windows x64, conexión a Internet durante la primera instalación y permiso para instalar Python en tu cuenta de usuario. No se requieren permisos de administrador en una configuración habitual; en equipos administrados pueden existir restricciones. El instalador no sobrescribe archivos NEC ni modifica intencionalmente instalaciones previas de Python.

**Descarga oficial de respaldo:** [Python 3.12.10 para Windows x64](https://www.python.org/downloads/release/python-31210/). Esta es la última versión 3.12 que publicó un instalador clásico de Windows de 64 bits; las actualizaciones posteriores de la rama no distribuyen instalador binario clásico.

### Alternativa: instalación manual con PowerShell

Si prefieres controlar cada paso y ya tienes Python 3.12 de 64 bits, abre PowerShell en la carpeta del repositorio:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\examples\run_bs2.py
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

Descarga desde **[Releases → Assets → momwire-python-win64.zip](https://github.com/sergiozxp/momwire-python/releases/tag/v1.0-win64)**, descomprime el ZIP (sin carpeta intermedia) y ejecuta **`Instalar_momwire.bat`**: verifica Python, ofrece instalarlo si falta, instala momwire y muestra su versión antes de terminar. Después, haz doble clic en **`Ejecutar_momwire.bat`** para abrir el selector NEC; usa este mismo archivo BAT para las siguientes simulaciones.

El selector empieza en la carpeta del BAT. El motor oficial `momwire-nec2c.exe` recibe **el archivo NEC original, sin modificar ninguna tarjeta**.

**Dónde se guarda el resultado:** si existe una carpeta `salidas` dos niveles por encima de la carpeta que contiene `seleccionar_y_ejecutar.py`, el archivo `nombre_momwire.out` se guarda allí; si no, se guarda junto al archivo NEC. Ejemplo: si el script está en `C:\\antenas\\motores\\momwire-python-main`, la salida se guarda en `C:\\antenas\\salidas` cuando esa carpeta existe.

Al finalizar, el lanzador muestra en la consola **Bloques de frecuencia : N** (líneas `FREQUENCY :`) y **Bloques de patron : N** (líneas `RADIATION PATTERNS`). Advierte con **ATENCION** cuando el archivo contiene `ERROR`, imprime la ruta del `.out` y el mensaje **«Suba este archivo al visor, eligiendo el motor momwire.»**. Abre automáticamente el Explorador de Windows con el archivo de salida seleccionado; **no pregunta si deseas abrir el Bloc de notas**.

Si momwire rechaza una instrucción o informa `ERROR:`, el lanzador muestra el problema y escribe `nombre_momwire_error.txt` **junto al archivo NEC original**, como antes. Si ya existe el archivo de salida, solicita confirmación antes de reemplazarlo. Los archivos `.nec` nunca se sobrescriben.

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

## Propuesta de formato JSON común

- [Propuesta de formato JSON general de entrada y salida para Momwire (borrador v0.1.0)](docs/json-format-proposal.md). Documento de referencia para el desarrollo futuro; no describe funcionalidades ya implementadas.
