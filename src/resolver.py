"""Busca y verifica un montaje de seis piezas sobre una cuadrícula 3D.

Esta es una versión organizada y portable de ``codigo_original/solve_burr_task.py``.
Conserva las mismas máscaras, huecos, giros y movimientos de ese experimento.
La reflexión global reproduce la corrección documentada en el estudio.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Final

Coordenada = tuple[int, int, int]
Cubos = frozenset[Coordenada]
Direccion = tuple[int, int, int]

# Orden original de las piezas 1-6, traducido a las letras usadas en la guía.
PIEZAS: Final[dict[str, tuple[int, ...]]] = {
    "E": (15, 15, 15, 15, 15, 15),
    "D": (15, 12, 15, 12, 12, 15),
    "F": (15, 12, 8, 8, 12, 15),
    "A": (15, 12, 4, 12, 12, 15),
    "C": (15, 10, 8, 12, 14, 15),
    "B": (15, 12, 8, 10, 15, 15),
}
ORDEN_PIEZAS: Final[tuple[str, ...]] = tuple(PIEZAS)

# (eje longitudinal: 0=x, 1=y, 2=z; desplazamiento en la cruz de referencia).
HUECOS: Final[tuple[tuple[int, Coordenada], ...]] = (
    (0, (0, 1, 2)),
    (0, (0, 3, 2)),
    (1, (2, 0, 1)),
    (1, (2, 0, 3)),
    (2, (1, 2, 0)),
    (2, (3, 2, 0)),
)
DIRECCIONES: Final[tuple[Direccion, ...]] = (
    (1, 0, 0), (-1, 0, 0), (0, 1, 0),
    (0, -1, 0), (0, 0, 1), (0, 0, -1),
)
DISTANCIA_LIBRE: Final[int] = 7


@dataclass(frozen=True)
class Colocacion:
    """Una pieza, su hueco, orientación y posiciones ocupadas."""

    hueco: int
    pieza: str
    invertida: bool
    giros: int
    cubos: Cubos


@dataclass(frozen=True)
class Movimiento:
    """Pieza que se retira y dirección, o ``None`` para la última pieza."""

    pieza: str
    direccion: Direccion | None


def cubos_de_mascaras(mascaras: tuple[int, ...]) -> Cubos:
    """Decodifica seis secciones de 2 x 2 bits en coordenadas (i, j, k)."""
    return frozenset(
        (i, j, k)
        for i, mascara in enumerate(mascaras)
        for j, k in product(range(2), repeat=2)
        if mascara & (1 << (j + 2 * k))
    )


def colocar_en_hueco(
    pieza: str, hueco: int, invertida: bool, giros: int
) -> Cubos:
    """Transforma la pieza a coordenadas globales mediante giros ortogonales."""
    eje, origen = HUECOS[hueco]
    resultado: set[Coordenada] = set()
    for i, j, k in cubos_de_mascaras(PIEZAS[pieza]):
        if invertida:
            i, j = 5 - i, 1 - j
        for _ in range(giros):
            j, k = 1 - k, j
        if eje == 0:
            local = (i, j, k)
        elif eje == 1:
            local = (1 - j, i, k)
        else:
            local = (j, k, i)
        resultado.add(tuple(local[n] + origen[n] for n in range(3)))
    return frozenset(resultado)


@lru_cache(maxsize=None)
def orientaciones(hueco: int, pieza: str) -> tuple[Colocacion, ...]:
    """Genera como máximo ocho orientaciones; elimina duplicados geométricos."""
    unicas: dict[Cubos, Colocacion] = {}
    for invertida in (False, True):
        for giros in range(4):
            cubos = colocar_en_hueco(pieza, hueco, invertida, giros)
            unicas.setdefault(
                cubos, Colocacion(hueco, pieza, invertida, giros, cubos)
            )
    return tuple(unicas.values())


def buscar_montajes() -> list[tuple[Colocacion, ...]]:
    """Enumera montajes sin solapamientos en los seis huecos fijos."""
    resultados: list[tuple[Colocacion, ...]] = []

    def visitar(
        indice: int,
        usadas: frozenset[str],
        ocupados: Cubos,
        elegidas: tuple[Colocacion, ...],
    ) -> None:
        if indice == len(HUECOS):
            resultados.append(elegidas)
            return
        for pieza in ORDEN_PIEZAS:
            if pieza in usadas:
                continue
            for candidata in orientaciones(indice, pieza):
                if candidata.cubos.isdisjoint(ocupados):
                    visitar(
                        indice + 1,
                        usadas | {pieza},
                        ocupados | candidata.cubos,
                        elegidas + (candidata,),
                    )

    visitar(0, frozenset(), frozenset(), ())
    return resultados


def trasladar(cubos: Cubos, direccion: Direccion, distancia: int) -> Cubos:
    """Mueve todos los cubos por una traslación entera sin modificar el original."""
    dx, dy, dz = direccion
    return frozenset(
        (x + distancia * dx, y + distancia * dy, z + distancia * dz)
        for x, y, z in cubos
    )


def buscar_desmontaje(piezas: dict[str, Cubos]) -> tuple[Movimiento, ...] | None:
    """Busca extracciones individuales rectilíneas sobre los tres ejes."""
    if set(piezas) != set(PIEZAS):
        raise ValueError("El montaje debe contener exactamente las piezas A-F")

    def visitar(restantes: frozenset[str]) -> tuple[Movimiento, ...] | None:
        if len(restantes) == 1:
            return (Movimiento(next(iter(restantes)), None),)
        for pieza in ORDEN_PIEZAS:
            if pieza not in restantes:
                continue
            otras = frozenset().union(
                *(piezas[nombre] for nombre in restantes if nombre != pieza)
            )
            for direccion in DIRECCIONES:
                if all(
                    trasladar(piezas[pieza], direccion, paso).isdisjoint(otras)
                    for paso in range(1, DISTANCIA_LIBRE + 1)
                ):
                    siguiente = visitar(restantes - {pieza})
                    if siguiente is not None:
                        return (Movimiento(pieza, direccion),) + siguiente
        return None

    return visitar(frozenset(piezas))


def reflejar_en_x(piezas: dict[str, Cubos]) -> dict[str, Cubos]:
    """Refleja la escena completa, como se hizo al corregir la guía."""
    return {
        nombre: frozenset((-1 - x, y, z) for x, y, z in cubos)
        for nombre, cubos in piezas.items()
    }


def reflejar_movimientos(movimientos: tuple[Movimiento, ...]) -> tuple[Movimiento, ...]:
    """Aplica al recorrido la misma reflexión geométrica que a las piezas."""
    resultado = []
    for paso in movimientos:
        if paso.direccion is None:
            direccion = None
        else:
            dx, dy, dz = paso.direccion
            direccion = (-dx, dy, dz)
        resultado.append(Movimiento(paso.pieza, direccion))
    return tuple(resultado)


def verificar_desmontaje(piezas: dict[str, Cubos], pasos: tuple[Movimiento, ...]) -> bool:
    """Comprueba la ausencia de colisiones para el recorrido completo dado."""
    if set(piezas) != set(PIEZAS) or len(pasos) != len(piezas):
        return False
    if {paso.pieza for paso in pasos} != set(piezas):
        return False
    ocupados: set[Coordenada] = set()
    for cubos in piezas.values():
        if not cubos.isdisjoint(ocupados):
            return False
        ocupados.update(cubos)
    restantes = set(piezas)
    for indice, paso in enumerate(pasos):
        if indice == len(pasos) - 1:
            return paso.direccion is None and restantes == {paso.pieza}
        if paso.direccion not in DIRECCIONES:
            return False
        otras = frozenset().union(
            *(piezas[nombre] for nombre in restantes if nombre != paso.pieza)
        )
        if any(
            not trasladar(piezas[paso.pieza], paso.direccion, n).isdisjoint(otras)
            for n in range(1, DISTANCIA_LIBRE + 1)
        ):
            return False
        restantes.remove(paso.pieza)
    return False


def estudiar() -> dict[str, object]:
    """Reproduce el resultado y comprueba la corrección reflejada."""
    soluciones = buscar_montajes()
    if not soluciones:
        raise RuntimeError("No se encontró ningún montaje")
    inicial = {c.pieza: c.cubos for c in soluciones[0]}
    recorrido_original = buscar_desmontaje(inicial)
    if recorrido_original is None:
        raise RuntimeError("La primera solución no tiene el desmontaje buscado")
    corregido = reflejar_en_x(inicial)
    recorrido_corregido = reflejar_movimientos(recorrido_original)
    if not verificar_desmontaje(corregido, recorrido_corregido):
        raise RuntimeError("La verificación del recorrido corregido ha fallado")
    return {
        "piezas": {
            nombre: {"mascaras": list(mascaras), "cubos": len(cubos_de_mascaras(mascaras))}
            for nombre, mascaras in PIEZAS.items()
        },
        "numero_de_montajes_en_la_plantilla": len(soluciones),
        "cubos_en_la_cruz": len(frozenset().union(*corregido.values())),
        "desmontaje_corregido": [
            {"pieza": paso.pieza, "direccion": paso.direccion}
            for paso in recorrido_corregido
        ],
        "orden_de_montaje": [paso.pieza for paso in reversed(recorrido_corregido)],
        "verificado_en_modelo": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Muestra el resultado en JSON")
    args = parser.parse_args()
    resultado = estudiar()
    if args.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
        return
    print("Montajes encontrados:", resultado["numero_de_montajes_en_la_plantilla"])
    print("Volumen de la cruz:", resultado["cubos_en_la_cruz"], "cubos")
    print("Orden de montaje:", " → ".join(resultado["orden_de_montaje"]))
    print("Desmontaje corregido:")
    for paso in resultado["desmontaje_corregido"]:
        print(f"  {paso['pieza']}: {paso['direccion']}")
    print("Recorrido verificado en el modelo; pendiente de prueba con las piezas reales.")


if __name__ == "__main__":
    main()
