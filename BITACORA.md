# Bitácora

| Fecha | Predicción / decisión | Cambio | Prueba y evidencia | Commit |
|---|---|---|---|---|
| 10/12/2026 | Utilizar Python 3.12 y un entorno virtual independiente. | Configuración de VS Code e instalación de dependencias. | Python 3.12.10 operativo. | Preliminar |
| 10/12/2026 | Conservar la geometría y conectividad suministradas. | Se mantienen malla_base.mac y malla_2d.py. | 5 pruebas originales aprobadas. | Preliminar |
| 10/12/2026 | Utilizar Euler-Bernoulli como referencia independiente. | Implementación de referencia.py. | Eje neutro de 250 mm, rigidez de 1,70e13 N mm² y desplazamiento de -3,829657 mm. | Preliminar |
| 10/12/2026 | Representar la viga mediante PLANE182 y nodos compartidos. | Implementación de modelo_base.mac. | Resultante teórica de carga de -40000 N. | Preliminar |
| 10/12/2026 | Automatizar propiedades, contorno, cargas y extracción. | Implementación de modelo.py. | Comprobación de sintaxis y 5 pruebas aprobadas. | Preliminar |
| 10/12/2026 | Automatizar las verificaciones y figuras. | Creación de postproceso.py. | Comprobación de sintaxis y funcionamiento de --help. | Preliminar |
| 10/12/2026 | Distribuir las tareas debido a la falta de almacenamiento para instalar ANSYS. | Scarlette prepara el proyecto y Gabriela ejecuta los modelos. | Entorno Python configurado en ambos computadores. | Preliminar |
| 10/12/2026 | Mantener el historial del proyecto. | Creación del repositorio GitHub. | Primer commit de implementación preliminar. | de75a50 |
| 11/12/2026 | Comprobar la conexión entre Python y MAPDL. | Instalación y ejecución en el computador de Gabriela. | Python 3.12.10, PyMAPDL 0.74.1 y MAPDL 26.1. Cinco pruebas aprobadas. | Pendiente de cierre |
| 11/12/2026 | Verificar el caso base APDL. | Ejecución de M1 con 320 elementos. | Desplazamiento de -3,930829 mm y reacciones de 20000 N por apoyo. Cumple equilibrio. | Pendiente de cierre |
| 11/12/2026 | Comprobar equivalencia entre implementaciones. | Comparación del caso M1 APDL y PyMAPDL. | Coincidencia de las cinco variables reportadas. | Pendiente de cierre |
| 11/12/2026 | Evaluar la influencia de la discretización. | Ejecución de M1, M2 y M3. | Cambios M2-M3 de 0,3939% en desplazamiento, 0,0268% en madera y 0,0264% en hormigón. | Pendiente de cierre |
| 11/12/2026 | Seleccionar una discretización que cumpla los criterios con menor costo computacional. | Selección de M2 con 1280 elementos. | Cumple los límites establecidos y utiliza un 75% menos de elementos que M3. | Pendiente de cierre |
| 11/12/2026 | Evaluar la influencia física de la carga y la rigidez del hormigón. | Ejecución de nueve casos paramétricos en M2. | Nueve casos ejecutados correctamente. | Pendiente de cierre |
| 11/12/2026 | Comprobar la respuesta lineal y las tolerancias. | Ejecución del postproceso con los resultados del solver. | 63 comprobaciones con tolerancia aprobadas, sin incumplimientos. | Pendiente de cierre |
| 11/12/2026 | Conservar la trazabilidad de las ejecuciones. | Organización de resultados CSV, JSON, registros y figuras. | Archivos incorporados en salidas e informe/figures. | Pendiente de cierre |
| 11/12/2026 | Mantener el formato solicitado por el docente. | Actualización del informe LaTeX con los resultados definitivos. | Compilación en Overleaf de tres páginas. | Pendiente de cierre |

## Contribuciones de las integrantes

- Scarlette Vargas Guerrero: configuración del entorno Python, incorporación de los códigos, ejecución de pruebas, organización del repositorio, procesamiento de resultados y preparación del informe LaTeX.

- Gabriela Soto Guzman: configuración del entorno de ejecución, instalación de ANSYS, comprobación de PyMAPDL, ejecución del modelo APDL, estudio de convergencia, análisis paramétrico y recopilación de resultados y registros.

## Revisión cruzada

Los resultados obtenidos por Gabriela fueron compartidos
con Scarlette para su procesamiento y contraste con la
referencia analítica y los criterios del encargo.


## Incidencias y limitaciones

La instalación local de ANSYS en el computador de
Scarlette no fue posible debido a la falta de almacenamiento.
Las ejecuciones se realizaron en el computador de Gabriela.

Se registraron advertencias auxiliares del solver, sin
casos fallidos ni incumplimientos en las verificaciones
con tolerancia.

Las comprobaciones realizadas corresponden a una
verificación numérica. No se realizó validación experimental.

## Actividades pendientes de cierre

- Confirmar la revisión cruzada entre las integrantes.
- Actualizar la declaración de uso de IA.
- Revisar las instrucciones de reproducción.
- Actualizar el repositorio y registrar el commit definitivo.
- Comprobar el contenido del ZIP y PDF de entrega.