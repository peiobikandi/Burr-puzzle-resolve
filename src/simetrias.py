"""Análisis adicional: equivalencia de los montajes bajo rotaciones rígidas.

Este análisis se añadió al preparar el estudio; no formaba parte del primer
script utilizado durante la resolución del puzle.
"""

from __future__ import annotations

from itertools import permutations, product

from src.resolver import HUECOS, Cubos, buscar_montajes, colocar_en_hueco


def signo_permutacion(permutacion: tuple[int, int, int]) -> int:
    inversiones = sum(
        permutacion[i] > permutacion[j]
        for i in range(3)
        for j in range(i + 1, 3)
    )
    return -1 if inversiones % 2 else 1


def rotaciones_propias():
    """Genera las 24 rotaciones ortogonales propias de un cubo."""
    for permutacion in permutations(range(3)):
        for signos in product((1, -1), repeat=3):
            if signo_permutacion(permutacion) * signos[0] * signos[1] * signos[2] == 1:
                yield permutacion, signos


def rotar(cubos: Cubos, permutacion: tuple[int, ...], signos: tuple[int, ...]) -> Cubos:
    """Rota alrededor del centro de la caja de coordenadas 0-5."""
    return frozenset(
        tuple(q[permutacion[i]] if signos[i] == 1 else 5 - q[permutacion[i]] for i in range(3))
        for q in cubos
    )


def firma(piezas: dict[str, Cubos]) -> tuple[tuple[str, tuple], ...]:
    return tuple((nombre, tuple(sorted(cubos))) for nombre, cubos in sorted(piezas.items()))


def analizar() -> dict[str, int | bool]:
    soluciones = buscar_montajes()
    plantilla = frozenset().union(
        *(colocar_en_hueco("E", hueco, False, 0) for hueco in range(len(HUECOS)))
    )
    rotaciones = tuple(rotaciones_propias())
    conservan_plantilla = [r for r in rotaciones if rotar(plantilla, *r) == plantilla]
    primera = {c.pieza: c.cubos for c in soluciones[0]}
    orbita = {
        firma({nombre: rotar(cubos, *rotacion) for nombre, cubos in primera.items()})
        for rotacion in conservan_plantilla
    }
    firmas = {firma({c.pieza: c.cubos for c in solucion}) for solucion in soluciones}
    return {
        "rotaciones_del_cubo": len(rotaciones),
        "rotaciones_que_conservan_la_plantilla": len(conservan_plantilla),
        "montajes_encontrados": len(firmas),
        "montajes_en_la_misma_orbita": len(firmas & orbita),
        "todos_equivalentes_dentro_de_la_plantilla": firmas <= orbita,
    }


if __name__ == "__main__":
    for clave, valor in analizar().items():
        print(f"{clave}: {valor}")
