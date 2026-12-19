"""Genera seis figuras 3D del montaje corregido en color o blanco y negro.

Necesita las dependencias opcionales de ``requirements.txt``. Para el solver
en sí solo hace falta la biblioteca estándar de Python.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.resolver import buscar_montajes, reflejar_en_x

ORDEN = ("B", "D", "A", "C", "F", "E")
VECTORES = (None, (-1, 0, 0), (0, 0, 1), (0, 0, 1), (0, 1, 0), (1, 0, 0))
COLORES = {
    "A": "#287cbc", "B": "#efa333", "C": "#47a052",
    "D": "#d25043", "E": "#8650ad", "F": "#009fa9",
}


def dibujar(ax, piezas, nombres, destacada, desplazamiento=(0, 0, 0), blanco_y_negro=False):
    ubicaciones = {}
    for nombre in nombres:
        delta = desplazamiento if nombre == destacada else (0, 0, 0)
        ubicaciones[nombre] = {
            (x + delta[0], y + delta[1], z + delta[2])
            for x, y, z in piezas[nombre]
        }
    todos = set().union(*ubicaciones.values())
    minimo = [min(v[eje] for v in todos) - 1 for eje in range(3)]
    maximo = [max(v[eje] for v in todos) + 2 for eje in range(3)]
    dimensiones = [maximo[eje] - minimo[eje] for eje in range(3)]
    mascara = np.zeros(dimensiones, dtype=bool)
    colores = np.empty(dimensiones, dtype=object)
    dueno = {}
    for nombre, cubos in ubicaciones.items():
        for cubo in cubos:
            indice = tuple(cubo[eje] - minimo[eje] for eje in range(3))
            mascara[indice] = True
            colores[indice] = (
                "#eeeeee" if blanco_y_negro and nombre == destacada
                else "#ffffff" if blanco_y_negro else COLORES[nombre]
            )
            dueno[indice] = nombre
    superficies = ax.voxels(
        mascara, facecolors=colores, edgecolor="#111111" if blanco_y_negro else "#554e49",
        linewidth=0.75 if blanco_y_negro else 0.45, shade=not blanco_y_negro,
    )
    if blanco_y_negro:
        for indice, superficie in superficies.items():
            if dueno[indice] == destacada:
                superficie.set_hatch("////")
    ax.view_init(elev=25, azim=-121)
    ax.set_box_aspect(dimensiones)
    ax.set_axis_off()


def flecha(ax, paso):
    if paso in (3, 4):
        inicio, final = (0.09, 0.24), (0.09, 0.60)
    elif paso in (2, 5):
        inicio, final = (0.75, 0.84), (0.37, 0.84)
    elif paso == 6:
        inicio, final = (0.25, 0.84), (0.63, 0.84)
    else:
        return
    ax.annotate(
        "", xy=final, xytext=inicio, xycoords="axes fraction",
        arrowprops={"arrowstyle": "-|>", "color": "#111111", "lw": 2.8, "mutation_scale": 17},
        annotation_clip=False, zorder=10000,
    )


def generar(directorio: Path, blanco_y_negro: bool = True) -> list[Path]:
    directorio.mkdir(parents=True, exist_ok=True)
    base = {c.pieza: c.cubos for c in buscar_montajes()[0]}
    piezas = reflejar_en_x(base)
    archivos = []
    for indice, pieza in enumerate(ORDEN):
        figura = plt.figure(figsize=(10.2, 4), facecolor="white")
        antes = figura.add_subplot(121, projection="3d", proj_type="ortho")
        if indice == 0:
            dibujar(antes, piezas, ORDEN[:1], pieza, blanco_y_negro=blanco_y_negro)
            titulo = "PIEZA B: colócala así"
        else:
            direccion = VECTORES[indice]
            distancia = tuple(-4 * valor for valor in direccion)
            dibujar(antes, piezas, ORDEN[:indice + 1], pieza, distancia, blanco_y_negro)
            flecha(antes, indice + 1)
            titulo = f"ANTES: coloca {pieza}" + (" (rayada)" if blanco_y_negro else "")
        antes.set_title(titulo, fontsize=14, fontweight="bold", pad=-4)
        despues = figura.add_subplot(122, projection="3d", proj_type="ortho")
        dibujar(despues, piezas, ORDEN[:indice + 1], pieza, blanco_y_negro=blanco_y_negro)
        titulo = f"DESPUÉS: {pieza} colocada" + (" (rayada)" if blanco_y_negro else "")
        despues.set_title(titulo, fontsize=14, fontweight="bold", pad=-4)
        figura.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.01, wspace=0.02)
        destino = directorio / f"paso_{indice + 1}.png"
        figura.savefig(destino, dpi=180, facecolor="white")
        plt.close(figura)
        archivos.append(destino)
    return archivos


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=Path("salida/figuras"))
    parser.add_argument("--color", action="store_true", help="Usa los colores de la primera guía")
    opciones = parser.parse_args()
    for archivo in generar(opciones.salida, blanco_y_negro=not opciones.color):
        print(archivo)
