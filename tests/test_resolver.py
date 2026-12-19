"""Pruebas de geometría, recorrido y resultados del estudio."""

import contextlib
import io
import runpy
import unittest
from pathlib import Path

from src.resolver import (
    HUECOS,
    PIEZAS,
    Movimiento,
    buscar_desmontaje,
    buscar_montajes,
    colocar_en_hueco,
    cubos_de_mascaras,
    reflejar_en_x,
    reflejar_movimientos,
    estudiar,
    verificar_desmontaje,
)
from src.simetrias import analizar


class PruebasModelo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.soluciones = buscar_montajes()

    def test_volumenes_de_las_seis_piezas(self):
        volumenes = {nombre: len(cubos_de_mascaras(m)) for nombre, m in PIEZAS.items()}
        self.assertEqual(volumenes, {"E": 24, "D": 18, "F": 14, "A": 15, "C": 16, "B": 17})
        self.assertEqual(sum(volumenes.values()), 104)

    def test_todas_las_soluciones_ocupan_la_cruz_sin_colisiones(self):
        self.assertEqual(len(self.soluciones), 12)
        cruz = frozenset().union(
            *(colocar_en_hueco("E", hueco, False, 0) for hueco in range(len(HUECOS)))
        )
        self.assertEqual(len(cruz), 104)
        for solucion in self.soluciones:
            ocupados = set()
            for colocacion in solucion:
                self.assertTrue(colocacion.cubos.isdisjoint(ocupados))
                ocupados.update(colocacion.cubos)
            self.assertEqual(ocupados, cruz)

    def test_recorrido_original_y_reflejado(self):
        montaje = {p.pieza: p.cubos for p in self.soluciones[0]}
        recorrido = buscar_desmontaje(montaje)
        self.assertIsNotNone(recorrido)
        self.assertEqual([paso.pieza for paso in recorrido], ["E", "F", "C", "A", "D", "B"])
        self.assertTrue(verificar_desmontaje(montaje, recorrido))
        corregido = reflejar_en_x(montaje)
        reflejado = reflejar_movimientos(recorrido)
        self.assertTrue(verificar_desmontaje(corregido, reflejado))
        self.assertEqual(reflejar_en_x(corregido), montaje)
        self.assertEqual([p.pieza for p in reversed(reflejado)], ["B", "D", "A", "C", "F", "E"])

    def test_rechaza_un_movimiento_imposible(self):
        montaje = {p.pieza: p.cubos for p in self.soluciones[0]}
        recorrido = buscar_desmontaje(montaje)
        alterado = (Movimiento("E", (0, 0, 1)),) + recorrido[1:]
        self.assertFalse(verificar_desmontaje(montaje, alterado))

    def test_rotaciones_y_equivalencia_de_soluciones(self):
        self.assertEqual(
            analizar(),
            {
                "rotaciones_del_cubo": 24,
                "rotaciones_que_conservan_la_plantilla": 12,
                "montajes_encontrados": 12,
                "montajes_en_la_misma_orbita": 12,
                "todos_equivalentes_dentro_de_la_plantilla": True,
            },
        )

    def test_version_portable_coincide_con_todas_las_soluciones_del_original(self):
        ruta = Path(__file__).resolve().parents[1] / "codigo_original/solve_burr_task.py"
        with contextlib.redirect_stdout(io.StringIO()):
            original = runpy.run_path(str(ruta))
        letras = {1: "E", 2: "D", 3: "F", 4: "A", 5: "C", 6: "B"}

        def firma_original(solucion):
            return tuple(sorted(
                (letras[p], tuple(sorted(original["embed"](p, original["slots"][s], rev, giro))))
                for s, p, rev, giro in solucion
            ))

        def firma_portable(solucion):
            return tuple(sorted((c.pieza, tuple(sorted(c.cubos))) for c in solucion))

        self.assertEqual(
            {firma_original(s) for s in original["solutions"]},
            {firma_portable(s) for s in self.soluciones},
        )

    def test_estudio_devuelve_resultados_documentados(self):
        resultado = estudiar()
        self.assertEqual(resultado["numero_de_montajes_en_la_plantilla"], 12)
        self.assertEqual(resultado["cubos_en_la_cruz"], 104)
        self.assertEqual(resultado["orden_de_montaje"], ["B", "D", "A", "C", "F", "E"])
        self.assertTrue(resultado["verificado_en_modelo"])


if __name__ == "__main__":
    unittest.main()
