# H03 | Viga bicapa automatizada en APDL y PyMAPDL

## Integrantes

- Scarlette Vargas Guerrero.
- Gabriela Soto Guzman.

## Descripción

Modelación y verificación de una viga bicapa de madera
y hormigón mediante APDL y PyMAPDL, considerando un
modelo bidimensional de ancho constante de 200 mm,
elasticidad lineal y unión perfecta entre materiales.

Se utiliza una referencia independiente de Euler-Bernoulli
para contrastar los resultados numéricos.

## Entorno utilizado

- Visual Studio Code.
- Python 3.12.10.
- PyMAPDL 0.74.1.
- ANSYS MAPDL 2026 R1 (26.1), licencia Academic Student.
- Overleaf para la compilación del informe LaTeX.

## Estructura del proyecto

- apdl/: modelo APDL y generación de malla.
- datos/: propiedades, discretizaciones y casos paramétricos.
- src/: implementación, referencia analítica y postproceso.
- tests/: pruebas de geometría y distribución de cargas.
- salidas/: resultados, verificaciones, figuras y registros.
- informe/: código LaTeX, bibliografía y figuras.
- defensa/: plantilla individual suministrada por el docente.

## Instalación

Abrir la carpeta principal del proyecto en VS Code.
Ejecutar los siguientes comandos en PowerShell:

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Se requiere una instalación de ANSYS MAPDL con licencia
disponible para reproducir los análisis numéricos.

## Procedimiento de ejecución

### 1. Pruebas y comprobación del entorno

    .\.venv\Scripts\python.exe -m pytest -q

    .\.venv\Scripts\python.exe src/verificar_instalacion.py

### 2. Caso base APDL

    .\.venv\Scripts\python.exe src/ejecutar_apdl_base.py

### 3. Estudio de convergencia

    .\.venv\Scripts\python.exe src/estudio.py --fase convergencia

Se ejecutan las mallas M1, M2 y M3, con 320, 1280
y 5120 elementos, respectivamente.

### 4. Estudio paramétrico

    .\.venv\Scripts\python.exe src/estudio.py --fase parametrico --malla M2

Se seleccionó M2 por cumplir los criterios de convergencia
respecto a M3, utilizando un 75% menos de elementos.

Se ejecutan las nueve combinaciones de carga y módulo
de elasticidad del hormigón definidas en datos/casos.csv.

### 5. Postproceso

Para reproducir el postproceso de los resultados entregados,
ejecutar desde la carpeta principal:

    .\.venv\Scripts\python.exe src/postproceso.py --conv salidas/convergencia_20261211_001134_090402/resultados.csv --param salidas/parametrico_20261211_001719_134191/resultados.csv --apdl salidas/apdl_20261211_000303_476763/resultados_apdl.json

Si se realizan nuevas ejecuciones, sustituir las rutas
anteriores por las carpetas generadas en cada análisis.

El postproceso puede ejecutarse sin ANSYS, utilizando
los archivos CSV y JSON existentes.

## Resultados y verificaciones

El postproceso genera:

- salidas/verificacion.csv
- salidas/tabla_convergencia.csv
- salidas/convergencia.png
- salidas/sensibilidad.png

Se verifican el equilibrio vertical, la equivalencia
APDL-PyMAPDL, la convergencia de malla y la linealidad
respecto a la carga.

Los criterios de aceptación utilizados son:

- Equilibrio: 0,1%.
- Cambio M2-M3 del desplazamiento: 2%.
- Cambio M2-M3 de las tensiones: 5%.
- Equivalencia APDL-PyMAPDL: 0,1% (criterio propuesto).
- Linealidad de carga: 0,1% (criterio propuesto).

La comparación con Euler-Bernoulli es informativa.
Las verificaciones numéricas no constituyen una
validación experimental.

## Informe

El informe se genera desde informe/main.tex mediante
LaTeX, utilizando referencias.bib y las imágenes
almacenadas en informe/figures.

Formato A4, 11 puntos, márgenes de 2,4 cm y tres páginas.

## Verificación de entrega

Desde la carpeta principal del proyecto:

    python verificar_entrega.py .

Esta comprobación revisa la estructura de los archivos
y no sustituye la verificación técnica del modelo.

Se incluyen los registros de ejecución, versiones,
bitácora, declaración de uso de IA y datos del repositorio.

Se excluyen los entornos virtuales, archivos temporales,
credenciales y archivos binarios del solver.