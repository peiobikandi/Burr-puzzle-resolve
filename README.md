# Descripcion
Este proyecto esta creado para solucionar un puzle burr mediante el uso de la IA. Ademas de aprender a sistematizar la resolucion de un problema de forma logica y estructurada. 

# Estudio de un puzle burr de seis piezas

Estudio de cómo se reconstruyó y resolvió por ordenador un puzle de madera a partir de fotografías. Incluye la explicación, los programas originales, una versión reproducible, pruebas, ilustraciones y las guías de montaje en color y en blanco y negro.

**Resultado del modelo:** el orden de montaje propuesto es **B → D → A → C → F → E**. La solución se ha comprobado en el modelo idealizado; y se ha verificado el encaje con las piezas de madera reales.

## Empieza por aquí

- [Estudio en PDF](documentacion/Estudio_puzle_burr.pdf): método, algoritmo, modelo 3D, resultados, corrección del espejo, pruebas y código original.
- [Guía de montaje en blanco y negro](documentacion/Guia_puzle_blanco_y_negro.pdf): preparada para imprimir en A4.
- [Guía de montaje en color](documentacion/Guia_puzle_seis_piezas.pdf).
- [Código reproducible del resolvedor](src/resolver.py).
- [Código original utilizado durante la resolución](codigo_original/solve_burr_task.py).

## Organización

```text
src/                 Resolvedor portable, análisis de simetrías y figuras.
tests/               Pruebas del modelo y de los movimientos.
codigo_original/     Scripts originales, conservados como referencia histórica.
datos/               Fotografía de conjunto en gris sin metadatos EXIF.
figuras/             Seis ilustraciones del montaje en blanco y negro.
documentacion/       Estudio en PDF y Markdown y guías de montaje.
```

Los scripts de `codigo_original/` se conservan tal como se utilizaron; algunos usan rutas temporales como `/tmp` y, por ello, no se presentan como una instalación portable. Los de `src/` son la versión organizada posteriormente para facilitar la reproducción. El análisis de simetrías se añadió al preparar el estudio.

## Ejecutar el resolvedor

Se comprobó con **Python 3.12.16**. El resolvedor usa únicamente la biblioteca estándar de Python y no requiere instalar paquetes. Desde la carpeta raíz del proyecto:

```bash
python -m src.resolver
```

Para obtener el resultado en JSON:

```bash
python -m src.resolver --json
```

La salida debe indicar 12 montajes en la plantilla, 104 cubos y el orden `B → D → A → C → F → E`.

## Comprobar el resultado

```bash
python -m unittest discover -s tests -v
python -m src.simetrias
```

Las pruebas verifican los volúmenes, el llenado de la plantilla, la ausencia de colisiones, el recorrido original y reflejado, el rechazo de un movimiento incompatible y la equivalencia por rotación de los 12 montajes dentro de esta plantilla. También comparan todas las soluciones del programa portable con las del script original.

## Generar las ilustraciones

Esta parte sí requiere las dependencias opcionales indicadas en `requirements.txt`:

```bash
python -m pip install -r requirements.txt
python -m src.figuras --salida salida/blanco_y_negro
python -m src.figuras --color --salida salida/color
```

Por defecto, las figuras usan rayas para señalar la pieza nueva. En color se emplean los colores de la guía corregida. Los archivos generados van a `salida/`, una carpeta excluida de Git.

Para generar de nuevo el informe PDF a partir de su fuente Markdown, con las dependencias opcionales ya instaladas:

```bash
python -m src.generar_estudio --salida salida/Estudio_puzle_burr.pdf
```

## Método y alcance

Cada pieza se codificó en seis secciones de 2 × 2 cubos. Un algoritmo de búsqueda por retroceso explora piezas y orientaciones en seis posiciones prefijadas, descartando intersecciones. Una segunda búsqueda intenta extraer las piezas, una a una y en línea recta. La secuencia de montaje es el inverso de una secuencia válida de desmontaje.

El primer modelo se había reconstruido invertido como en un espejo. Tras detectar el problema en la pieza B, se reflejó el montaje completo y se comprobó de nuevo el recorrido. Los dibujos de este proyecto corresponden a esa versión corregida.

El modelo interpreta medidas y cortes a partir de imágenes: no simula tolerancias, redondeos, fricción, deformaciones, agarre ni movimientos simultáneos de varias piezas. Las 12 disposiciones y su equivalencia se refieren exclusivamente a la plantilla y las reglas descritas en el estudio; no prueban una unicidad universal del puzle físico.
