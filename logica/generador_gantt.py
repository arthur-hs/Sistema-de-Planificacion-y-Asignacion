from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import matplotlib.dates as mdates
import matplotlib.pyplot as plt


class GeneradorGantt:
    def calcular_cronograma(self, actividades: list[dict[str, Any]]) -> dict[str, Any]:
        if not actividades:
            return {
                "actividades": [],
                "fecha_inicio": "",
                "fecha_fin": "",
                "duracion_total": 0,
                "resumen": "No hay actividades registradas.",
            }

        actividad_por_id = {actividad["id"]: dict(actividad) for actividad in actividades}
        calculadas: dict[str, dict[str, Any]] = {}

        visitando: set[str] = set()

        def resolver(actividad_id: str) -> dict[str, Any]:
            if actividad_id in calculadas:
                return calculadas[actividad_id]
            if actividad_id in visitando:
                actividad = actividad_por_id[actividad_id]
                inicio = self._leer_fecha(actividad.get("fecha_inicio", ""))
                duracion = max(1, int(actividad.get("duracion", 1)))
                fin = inicio + timedelta(days=duracion - 1)
                calculadas[actividad_id] = {
                    **actividad,
                    "dependencia_id": "",
                    "fecha_inicio_dt": inicio,
                    "fecha_fin_dt": fin,
                    "fecha_inicio_calculada": inicio.strftime("%Y-%m-%d"),
                    "fecha_fin": fin.strftime("%Y-%m-%d"),
                    "duracion": duracion,
                    "estado": self._estado(inicio, fin),
                }
                return calculadas[actividad_id]

            visitando.add(actividad_id)
            actividad = actividad_por_id[actividad_id]
            inicio = self._leer_fecha(actividad.get("fecha_inicio", ""))
            duracion = max(1, int(actividad.get("duracion", 1)))
            dependencia = actividad.get("dependencia_id") or ""

            if dependencia and dependencia in actividad_por_id and dependencia != actividad_id:
                anterior = resolver(dependencia)
                inicio_dependencia = anterior["fecha_fin_dt"] + timedelta(days=1)
                if inicio < inicio_dependencia:
                    inicio = inicio_dependencia

            fin = inicio + timedelta(days=duracion - 1)
            actividad_calculada = {
                **actividad,
                "fecha_inicio_dt": inicio,
                "fecha_fin_dt": fin,
                "fecha_inicio_calculada": inicio.strftime("%Y-%m-%d"),
                "fecha_fin": fin.strftime("%Y-%m-%d"),
                "duracion": duracion,
                "estado": self._estado(inicio, fin),
            }
            calculadas[actividad_id] = actividad_calculada
            visitando.discard(actividad_id)
            return actividad_calculada

        ordenadas = [resolver(actividad["id"]) for actividad in actividades]
        ordenadas.sort(key=lambda item: item["fecha_inicio_dt"])
        inicio_global = min(item["fecha_inicio_dt"] for item in ordenadas)
        fin_global = max(item["fecha_fin_dt"] for item in ordenadas)
        duracion_total = (fin_global - inicio_global).days + 1

        return {
            "actividades": ordenadas,
            "fecha_inicio": inicio_global.strftime("%Y-%m-%d"),
            "fecha_fin": fin_global.strftime("%Y-%m-%d"),
            "duracion_total": duracion_total,
            "resumen": f"El proyecto inicia el {inicio_global:%Y-%m-%d} y finaliza el {fin_global:%Y-%m-%d}.",
        }

    def crear_imagen(self, cronograma: dict[str, Any], ruta: Path) -> Path | None:
        actividades = cronograma.get("actividades", [])
        if not actividades:
            return None

        ruta.parent.mkdir(parents=True, exist_ok=True)
        fig, ax = plt.subplots(figsize=(11, max(4, len(actividades) * 0.55)))
        colores = {"Pendiente": "#64748b", "En progreso": "#2563eb", "Finalizada": "#16a34a"}

        for indice, actividad in enumerate(actividades):
            inicio = actividad["fecha_inicio_dt"]
            fin = actividad["fecha_fin_dt"]
            ax.barh(
                indice,
                (fin - inicio).days + 1,
                left=mdates.date2num(inicio),
                color=colores.get(actividad["estado"], "#2563eb"),
                edgecolor="white",
                height=0.45,
            )

        ax.set_yticks(range(len(actividades)))
        ax.set_yticklabels([actividad["nombre"] for actividad in actividades])
        ax.invert_yaxis()
        ax.xaxis_date()
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
        ax.grid(axis="x", linestyle="--", alpha=0.35)
        ax.set_title("Diagrama de Gantt del Proyecto", fontsize=15, fontweight="bold")
        ax.set_xlabel("Calendario")
        plt.tight_layout()
        fig.savefig(ruta, dpi=160, bbox_inches="tight")
        plt.close(fig)
        return ruta

    def _leer_fecha(self, valor: str) -> datetime:
        try:
            return datetime.strptime(valor, "%Y-%m-%d")
        except (TypeError, ValueError):
            return datetime.today()

    def _estado(self, inicio: datetime, fin: datetime) -> str:
        hoy = datetime.today()
        if hoy < inicio:
            return "Pendiente"
        if hoy > fin:
            return "Finalizada"
        return "En progreso"
