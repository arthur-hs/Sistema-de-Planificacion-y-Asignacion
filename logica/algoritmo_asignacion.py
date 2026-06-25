from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ResultadoAsignacion:
    asignaciones: list[dict[str, Any]]
    costo_total: float
    resumen: str
    interpretacion: str


class AlgoritmoAsignacion:
    """Resuelve problemas de asignacion minimizando costo, tiempo o maximizando eficiencia."""

    def resolver(
        self,
        trabajadores: list[dict[str, Any]],
        tareas: list[dict[str, Any]],
        registros: list[dict[str, Any]],
        criterio: str = "Costo",
    ) -> ResultadoAsignacion:
        if not trabajadores or not tareas:
            return ResultadoAsignacion([], 0, "No hay informacion suficiente.", "Registre trabajadores y tareas.")

        valores = self._mapear_valores(registros)
        faltantes = self._detectar_faltantes(trabajadores, tareas, valores)
        if faltantes:
            nombres = ", ".join(faltantes[:4])
            extra = "..." if len(faltantes) > 4 else ""
            return ResultadoAsignacion(
                [],
                0,
                "Faltan datos para calcular una asignacion confiable.",
                f"Complete los valores pendientes: {nombres}{extra}",
            )

        n_trabajadores = len(trabajadores)
        n_tareas = len(tareas)
        n = max(n_trabajadores, n_tareas)
        maximizar = criterio.lower() == "eficiencia"

        matriz_original = []
        for trabajador in trabajadores:
            fila = []
            for tarea in tareas:
                fila.append(float(valores[(trabajador["id"], tarea["id"])]))
            matriz_original.append(fila)

        penalizacion = self._penalizacion(matriz_original, maximizar)
        matriz = []
        for i in range(n):
            fila = []
            for j in range(n):
                if i < n_trabajadores and j < n_tareas:
                    valor = matriz_original[i][j]
                    fila.append(-valor if maximizar else valor)
                else:
                    fila.append(penalizacion)
            matriz.append(fila)

        seleccion = self._buscar_mejor_asignacion(matriz)
        asignaciones: list[dict[str, Any]] = []
        total = 0.0

        for i, j in seleccion:
            if i < n_trabajadores and j < n_tareas:
                trabajador = trabajadores[i]
                tarea = tareas[j]
                valor = matriz_original[i][j]
                total += valor
                asignaciones.append(
                    {
                        "trabajador": self._etiqueta(trabajador),
                        "tarea": self._etiqueta(tarea),
                        "valor": valor,
                        "criterio": criterio,
                    }
                )

        if maximizar:
            resumen = f"Se encontro la combinacion con mayor eficiencia total: {total:.2f} puntos."
            interpretacion = "Cada tarea fue asignada al trabajador que aporta el mejor desempeno global."
        else:
            etiqueta = "costo" if criterio.lower() == "costo" else "tiempo"
            resumen = f"Se encontro la combinacion de menor {etiqueta} total: {total:.2f}."
            interpretacion = "La distribucion evita decisiones aisladas y optimiza el resultado completo del equipo."

        return ResultadoAsignacion(asignaciones, total, resumen, interpretacion)

    def _mapear_valores(self, registros: list[dict[str, Any]]) -> dict[tuple[str, str], float]:
        valores: dict[tuple[str, str], float] = {}
        for registro in registros:
            try:
                valores[(registro["trabajador_id"], registro["tarea_id"])] = float(registro["valor"])
            except (KeyError, TypeError, ValueError):
                continue
        return valores

    def _detectar_faltantes(
        self,
        trabajadores: list[dict[str, Any]],
        tareas: list[dict[str, Any]],
        valores: dict[tuple[str, str], float],
    ) -> list[str]:
        faltantes = []
        for trabajador in trabajadores:
            for tarea in tareas:
                if (trabajador["id"], tarea["id"]) not in valores:
                    faltantes.append(f"{self._etiqueta(trabajador)} / {self._etiqueta(tarea)}")
        return faltantes

    def _etiqueta(self, item: dict[str, Any]) -> str:
        codigo = str(item.get("codigo", "")).strip()
        nombre = str(item.get("nombre", "")).strip()
        return f"{codigo} - {nombre}" if codigo else nombre

    def _penalizacion(self, matriz: list[list[float]], maximizar: bool) -> float:
        numeros = [valor for fila in matriz for valor in fila]
        if not numeros:
            return 1_000_000
        limite = max(abs(valor) for valor in numeros) + 1_000_000
        return limite if not maximizar else 1_000_000

    def _buscar_mejor_asignacion(self, matriz: list[list[float]]) -> list[tuple[int, int]]:
        n = len(matriz)
        memo: dict[tuple[int, int], tuple[float, list[tuple[int, int]]]] = {}

        def dp(fila: int, mascara: int) -> tuple[float, list[tuple[int, int]]]:
            if fila == n:
                return 0.0, []
            clave = (fila, mascara)
            if clave in memo:
                return memo[clave]

            mejor_costo = float("inf")
            mejor_camino: list[tuple[int, int]] = []
            for columna in range(n):
                if not mascara & (1 << columna):
                    costo_restante, camino = dp(fila + 1, mascara | (1 << columna))
                    costo_total = matriz[fila][columna] + costo_restante
                    if costo_total < mejor_costo:
                        mejor_costo = costo_total
                        mejor_camino = [(fila, columna), *camino]

            memo[clave] = (mejor_costo, mejor_camino)
            return memo[clave]

        return dp(0, 0)[1]
