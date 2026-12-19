# Estudio: resolución de un puzle burr de seis piezas

## 1. Objetivo y alcance

Este documento explica cómo se construyó un modelo digital de las seis piezas de un puzle de madera, cómo se buscaron sus posiciones y movimientos, y qué programas se utilizaron para crear las guías. El estudio reproduce el experimento realizado y conserva los scripts originales en `codigo_original/`.

El resultado propuesto para montar el modelo es **B → D → A → C → F → E**. La comprobación se hizo por ordenador; no se ha probado personalmente el ajuste de las piezas físicas. El modelo se dedujo de fotografías y sus medidas son relativas.

## 2. Material de partida

Se utilizaron las fotografías aportadas por el propietario: vistas individuales de las piezas A-F y varias vistas del conjunto. La fotografía siguiente identifica las piezas por su posición: A, B y C en la fila superior; D, E y F en la inferior. Se incluye una copia en escala de grises sin metadatos EXIF. El archivo ZIP original de fotografías no se incorpora al proyecto.

![Fotografía de conjunto](../datos/foto_conjunto_sin_metadatos.jpg)

La pieza E es la barra lisa. La pieza D presenta dos muescas visibles con un perfil parecido a una letra E. Las demás tienen recortes de distintas profundidades y posiciones; sus nombres A-F son etiquetas de este estudio, no marcas grabadas en la madera.

## 3. Modelo tridimensional

Cada pieza se idealizó como una barra de **6 unidades de largo** y una sección exterior de **2 × 2 unidades**. Las unidades son cubos imaginarios de igual tamaño: no representan centímetros medidos. Para cada uno de los seis cortes transversales se indican qué cubos contienen madera.

Se usan coordenadas locales `(i, j, k)`: `i` recorre las seis secciones y `j` y `k` toman los valores 0 o 1. Una sección se codifica con una máscara de cuatro bits. La celda `(j, k)` está ocupada cuando el bit `j + 2*k` vale 1; en Python se comprueba con `mascara & (1 << (j + 2*k))`.

Por ejemplo, la máscara 12 es `1100` en binario. Contiene las celdas `(0,1)` y `(1,1)`; las dos celdas con `k=0` están vacías. La máscara 15 llena la sección y la máscara 8 contiene una sola celda.

| Letra | Identificador original | Seis máscaras | Cubos de madera |
| --- | --- | --- | --- |
| A | 4 | 15, 12, 4, 12, 12, 15 | 15 |
| B | 6 | 15, 12, 8, 10, 15, 15 | 17 |
| C | 5 | 15, 10, 8, 12, 14, 15 | 16 |
| D | 2 | 15, 12, 15, 12, 12, 15 | 18 |
| E | 1 | 15, 15, 15, 15, 15, 15 | 24 |
| F | 3 | 15, 12, 8, 8, 12, 15 | 14 |

Las máscaras son las del modelo de búsqueda original. La corrección posterior se aplicó reflejando el montaje completo, como se explica en la sección 7. El volumen total es de **104 cubos**.

## 4. Forma objetivo y supuestos

La forma objetivo se fijó de antemano: seis barras en una cruz tridimensional, dos paralelas a cada uno de los ejes X, Y y Z. El programa dispone de seis huecos o posiciones de referencia y ensaya una pieza por hueco. La unión de las seis barras completas ocupa 104 cubos en esta plantilla.

Esta plantilla limita lo que se busca. El programa no examina todas las formas imaginables que puedan construirse con las seis piezas, sino los montajes de esta cruz con las orientaciones y movimientos definidos aquí.

## 5. Algoritmo de montaje

El algoritmo es una búsqueda en profundidad con **retroceso** o *backtracking*. Para cada hueco intenta una pieza que todavía no haya utilizado. De cada una genera hasta ocho orientaciones: dos sentidos longitudinales y cuatro giros de 90 grados alrededor de su eje. Si dos orientaciones producen exactamente los mismos cubos, conserva solo una.

El conjunto de cubos de cada orientación permite comprobar una colisión mediante la intersección de conjuntos. Si la nueva pieza comparte alguna coordenada con las que ya están puestas, esa rama se descarta. Si no hay solapamiento, el algoritmo pasa al hueco siguiente; al completar los seis guarda la disposición.

```text
buscar(hueco, piezas_usadas, cubos_ocupados):
    si ya se han rellenado los seis huecos:
        guardar la disposición
    para cada pieza aún no usada:
        para cada orientación distinta de esa pieza:
            si no se solapa con los cubos ocupados:
                colocar la pieza y buscar el siguiente hueco
```

Como referencia, sin eliminar duplicados ni podar ramas, el límite de combinaciones de asignaciones y orientaciones sería 6! × 8^6 = **188.743.680**. Es una cota teórica para estas opciones, no el número de casos realmente examinados. La poda y las simetrías reducen la búsqueda.

## 6. Desmontaje y secuencia de montaje

Una disposición final sin solapamientos no demuestra por sí sola que se pueda construir. Por ello, un segundo procedimiento toma una disposición y trata de sacar las piezas una por una. Para cada pieza prueba las seis direcciones rectas: ±X, ±Y y ±Z.

El programa comprueba traslaciones enteras de 1 a 7 unidades y rechaza el movimiento si encuentra cubos de otra pieza. Siete unidades bastan para alejar una pieza más allá de la caja de referencia del modelo. Si una pieza puede salir, se elimina de la escena y se repite la búsqueda con las restantes; si una rama falla, se vuelve atrás.

El recorrido siguiente corresponde a la escena **corregida**. Las direcciones son las de los ejes matemáticos del modelo, no izquierda y derecha absolutas de la habitación. La última pieza queda libre al retirar las demás.

| Orden de retirada | Pieza | Dirección en el modelo corregido |
| --- | --- | --- |
| 1 | E | (-1, 0, 0) |
| 2 | F | (0, -1, 0) |
| 3 | C | (0, 0, -1) |
| 4 | A | (0, 0, -1) |
| 5 | D | (1, 0, 0) |
| 6 | B | Última pieza; ya está libre |

Al invertir este recorrido se obtiene el orden **B, D, A, C, F, E**. Las figuras muestran posiciones antes y después; la pieza rayada es la que se añade.

![Ejemplo de incorporación de la pieza D](../figuras/burr_bn_step_2.png)

![Inserción de la pieza lisa E](../figuras/burr_bn_step_6.png)

## 7. El error de espejo y su corrección

En la primera guía, el modelo presentaba la orientación invertida: el propietario observó que la pieza B solo parecía coincidir con una imagen en espejo. La comparación posterior confirmó que la disposición dibujada no representaba correctamente la mano de esa pieza. Una simple rotación de una pieza asimétrica no siempre corrige una reflexión.

Para corregir el conjunto se aplicó a cada cubo global la transformación `(x, y, z) → (-1-x, y, z)`. La misma reflexión cambia el signo de la componente X de los movimientos. Reflejar toda la escena conserva las relaciones de no solapamiento; aun así, se ejecutó una comprobación explícita de las trayectorias reflejadas.

Este error ilustra un límite del procedimiento: el algoritmo puede ser coherente con los datos que recibe y, aun así, estar resolviendo un modelo que no coincide con la pieza real. La reconstrucción a partir de fotos requiere comprobar también la orientación de las caras y de los recortes.

## 8. Resultados y análisis de simetría

La búsqueda original encontró **12 disposiciones** que no se solapaban en la plantilla. Cada una ocupa los 104 cubos de la cruz. La primera disposición se utilizó para buscar el desmontaje mostrado arriba.

Al preparar este estudio se añadió un análisis que no formaba parte del primer script. De las 24 rotaciones ortogonales propias de un cubo, 12 conservan la plantilla concreta en su orientación de referencia. Aplicándolas a la primera disposición se obtienen las 12 disposiciones encontradas. Por tanto, en este modelo y bajo estas restricciones, todas pertenecen a una misma clase por rotación.

Esto **no prueba** que el puzle físico tenga una única solución bajo cualquier regla: el experimento no explora otras formas objetivo ni todas las secuencias de movimientos posibles.

## 9. Verificación realizada

Las pruebas incluidas en `tests/` comprueban los volúmenes de A-F, las 12 disposiciones, el llenado completo de la plantilla y la ausencia de intersecciones. También verifican el desmontaje original y el reflejado, confirman el orden de montaje y rechazan una dirección de extracción incompatible. Otra prueba reproduce el análisis de simetrías. Una comprobación adicional ejecuta el script histórico y compara todas sus soluciones, cubo por cubo, con las de la versión portable.

Para volver a ejecutar las verificaciones desde la carpeta del proyecto:

```bash
python -m unittest discover -s tests -v
python -m src.resolver
python -m src.simetrias
```

Las pruebas comprueban el **programa y sus datos de entrada**. No son una prueba física de que las muescas reales tengan exactamente las medidas supuestas.

## 10. Programas y archivos utilizados

El primer resolvedor fue un script de Python creado para este caso, conservado en `codigo_original/solve_burr_task.py`. La búsqueda usa conjuntos y recursión de la biblioteca estándar. Los dibujos se realizaron con NumPy y Matplotlib; las guías PDF se generaron con ReportLab. Para la guía en blanco y negro se utilizó Ghostscript para convertir el PDF a escala de grises.

El entorno de ejecución utilizado fue Python 3.12.16, NumPy 2.3.5, Matplotlib 3.10.8 y ReportLab 4.4.10. El resolvedor portable `src/resolver.py` no necesita paquetes externos. Para regenerar las figuras se pueden instalar los paquetes de `requirements.txt`.

El código de `codigo_original/` se conserva sin modificar e incluye rutas temporales propias del entorno en que se ejecutó. La carpeta `src/` contiene una versión organizada y portable que reproduce el cálculo; `src/simetrias.py` es el análisis añadido para este estudio.

## 11. Limitaciones

- Las formas se interpretaron manualmente a partir de fotos; no son un escaneo tridimensional ni incluyen medidas físicas comprobadas.
- Las piezas se representan como cubos perfectos: no se modelan el redondeo, la holgura, la fricción, la deformación o las variaciones de fabricación.
- La búsqueda limita la forma final a una plantilla y considera extracciones individuales rectas; no investiga giros durante el movimiento ni maniobras coordinadas de varias piezas.
- La estabilidad mientras se sostiene el conjunto con la mano no se simula.
- Se detectó y corrigió un error de espejo; la coincidencia final con las piezas de madera debe verificarse físicamente y sin forzar.

## 12. Pequeño glosario

**Voxel:** unidad cúbica utilizada para representar un volumen en una cuadrícula 3D.

**Máscara de bits:** número cuyos bits indican qué celdas de una sección están ocupadas.

**Backtracking:** búsqueda que avanza probando opciones y vuelve atrás cuando encuentra un conflicto.

**Intersección:** coordenadas comunes a dos conjuntos. Si dos piezas comparten una coordenada, el modelo considera que colisionan.

**Simetría por rotación:** transformación que gira toda la construcción sin cambiar sus relaciones geométricas.

## 13. Código original del resolvedor

La siguiente es una copia literal del script original. Se mantiene la numeración original 1-6; la tabla de la sección 3 la relaciona con las letras A-F. Los resultados impresos por este archivo corresponden al modelo anterior a la reflexión global.

```python
import itertools
P={1:[15]*6, 2:[15,12,15,12,12,15], 3:[15,12,8,8,12,15], 4:[15,12,4,12,12,15], 5:[15,10,8,12,14,15], 6:[15,12,8,10,15,15]}

def cells(masks):
 return {(i,j,k) for i,m in enumerate(masks) for j in range(2) for k in range(2) if m&(1<<(j+2*k))}
# each slot maps length i, j and k perpendicular to x/y/z
slots=[(0,(0,1,2)),(0,(0,3,2)),(1,(2,0,1)),(1,(2,0,3)),(2,(1,2,0)),(2,(3,2,0))]
def embed(piece,slot,rev,turn):
 axis,offset=slot; out=set()
 for i,j,k in cells(P[piece]):
  if rev:
   i=5-i
   j=1-j
  for _ in range(turn):j,k=1-k,j
  q=([i,j,k] if axis==0 else [1-j,i,k] if axis==1 else [j,k,i])
  out.add(tuple(q[t]+offset[t] for t in range(3)))
 return out
opts={}
for s,slot in enumerate(slots):
 for p in P:
  unique={}
  for rev in range(2):
   for turn in range(4):
    cs=frozenset(embed(p,slot,rev,turn));unique.setdefault(cs,(rev,turn))
  opts[s,p]=[(c,*v) for c,v in unique.items()]
solutions=[]
def visit(s, used, occupied, selected):
 if s==6:
  solutions.append(selected[:]);return
 for p in P:
  if p in used:continue
  for c,rev,turn in opts[s,p]:
   if not c&occupied:
    visit(s+1,used|{p},occupied|c,selected+[(s,p,rev,turn)])
visit(0,set(),set(),[])
print('volumes',[(p,len(cells(m))) for p,m in P.items()]);print('solutions',len(solutions));print(*solutions[:5],sep='\n')

def paths(sol):
 csets={p: set(embed(p,slots[s],rev,turn)) for s,p,rev,turn in sol}
 axes=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
 def rec(remaining,seq):
  if len(remaining)==1:
   return seq+[(next(iter(remaining)),None)]
  for p in remaining:
   occupied=set().union(*(csets[q] for q in remaining if q!=p))
   for d in axes:
    if all(not ({(x+step*d[0],y+step*d[1],z+step*d[2]) for x,y,z in csets[p]}&occupied) for step in range(1,8)):
     ans=rec(remaining-{p},seq+[(p,d)])
     if ans:return ans
  return None
 return rec(set(csets),[])
print('path:',paths(solutions[0]))
```

## 14. Código original de comprobación del reflejo

Este segundo script refleja la primera solución encontrada y comprueba que cada pieza de la secuencia pueda colocarse sin intersecciones. Sus rutas `/tmp` son las del entorno original; en `src/resolver.py` se proporciona una alternativa portable.

```python
import sys
sys.path.insert(0,'/tmp')
import solve_burr_task as b

sol=b.solutions[0]
old={p:set(b.embed(p,b.slots[s],r,t)) for s,p,r,t in sol}
new={p:{(-1-x,y,z) for x,y,z in cells} for p,cells in old.items()}
order=[6,2,4,5,3,1]
vecs=[None,(-1,0,0),(0,0,1),(0,0,1),(0,1,0),(1,0,0)]
occupied=set()
for p,d in zip(order,vecs):
    final=new[p]
    if final&occupied:
        raise ValueError(f'Colisión final de pieza {p}')
    if d:
        for n in range(1,8):
            shifted={(x-n*d[0],y-n*d[1],z-n*d[2]) for x,y,z in final}
            if shifted&occupied:
                raise ValueError(f'Colisión en el desplazamiento de pieza {p}, distancia {n}')
    print(f'pieza {p}: colocación y recorrido sin intersecciones')
    occupied |= final
```
