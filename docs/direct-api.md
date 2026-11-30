# API directa experimental (Momwire 0.99.0)

La instalación anterior se conserva; requirements-api.txt fija la versión nueva.
Python 3.12 x64: crear un entorno independiente e instalar con pip install -r requirements-api.txt.

Ejecutar:
```
python momwire_api.py --solver bs2 examples/api_dipole_jacket.json resultado.json
python momwire_api.py --solver razor2p examples/api_dipole_jacket.json resultado.json
```

JSON: coordenadas y radios en metros, conductividad en S/m, frecuencias en MHz,
ángulos en grados, feed_arclength en metros desde el inicio del hilo.
Un único puerto de tensión; el índice de hilo empieza en cero. Suelo free, pec o
sommerfeld (eps_r y sigma). La ganancia se normaliza a potencia aceptada,
no incluye pérdida de desadaptación. La matriz se indexa [theta][phi].
Se reutiliza pattern_fields de Momwire, una interfaz interna fijada a 0.99.0.
No es una implementación universal de las capacidades de Momwire.
El modo .nec usa el lector NEC-2 ampliado y entrega únicamente impedancia
del primer grupo, no patrones ni barridos. No pasar decks NEC-5 como NEC-2.

Empaquetado experimental: PyInstaller --onedir con dependencias recopiladas.
El EXE no necesita una instalación de Python, pero debe conservar su carpeta.
No se reemplazan los motores existentes ni el servidor. Los resultados no
están todavía certificados ni integrados con el contrato JSON de NEC2CG.
La prueba compara impedancias con y sin aislamiento, no certifica su exactitud.
