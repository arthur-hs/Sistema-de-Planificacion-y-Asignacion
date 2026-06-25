from __future__ import annotations

from datetime import date, datetime, timedelta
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
                "interpretacion": "Registre actividades, fechas, duraciones y precedencias para construir el cronograma.",
                "conclusion": "El proyecto aun no tiene una ruta de trabajo definida.",
            }

        actividad_por_id = {actividad["id"]: dict(actividad) for actividad in actividades}
        calculadas: dict[str, dict[str, Any]] = {}
        visitando: set[str] = set()

        def resolver(actividad_id: str) -> dict[str, Any]:
            if actividad_id in calculadas:
                return calculadas[actividad_id]
            if actividad_id in visitando:
                actividad = actividad_por_id[actividad_id]
                inicio_original = self._leer_fecha(actividad.get("fecha_inicio", ""))
                inicio = inicio_original
                duracion = max(1, int(actividad.get("duracion", 1)))
                fin = inicio + timedelta(days=duracion - 1)
                calculadas[actividad_id] = {
                    **actividad,
                    "dependencia_id": "",
                    "dependencia_nombre": "Sin dependencia",
                    "fecha_inicio_dt": inicio,
                    "fecha_fin_dt": fin,
                    "fecha_inicio_original": self._formatear_fecha(inicio_original),
                    "fecha_inicio_calculada": self._formatear_fecha(inicio),
                    "fecha_fin": self._formatear_fecha(fin),
                    "duracion": duracion,
                    "estado": self._estado(inicio, fin),
                    "ajustada_por_dependencia": False,
                }
                return calculadas[actividad_id]

            visitando.add(actividad_id)
            actividad = actividad_por_id[actividad_id]
            inicio_original = self._leer_fecha(actividad.get("fecha_inicio", ""))
            inicio = inicio_original
            duracion = max(1, int(actividad.get("duracion", 1)))
            dependencia = actividad.get("dependencia_id") or ""
            dependencia_nombre = self._nombre_dependencia(dependencia, actividad_por_id)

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
                "fecha_inicio_original": self._formatear_fecha(inicio_original),
                "fecha_inicio_calculada": self._formatear_fecha(inicio),
                "fecha_fin": self._formatear_fecha(fin),
                "dependencia_nombre": dependencia_nombre,
                "duracion": duracion,
                "estado": self._estado(inicio, fin),
                "ajustada_por_dependencia": inicio != inicio_original,
            }
            calculadas[actividad_id] = actividad_calculada
            visitando.discard(actividad_id)
            return actividad_calculada

        ordenadas = [resolver(actividad["id"]) for actividad in actividades]
        ordenadas.sort(key=lambda item: item["fecha_inicio_dt"])
        inicio_global = min(item["fecha_inicio_dt"] for item in ordenadas)
        fin_global = max(item["fecha_fin_dt"] for item in ordenadas)
        duracion_total = (fin_global - inicio_global).days + 1
        conteo_estados = self._contar_estados(ordenadas)
        con_precedencia = sum(1 for item in ordenadas if item.get("dependencia_id"))
        ajustadas = [item["nombre"] for item in ordenadas if item.get("ajustada_por_dependencia")]

        return {
            "actividades": ordenadas,
            "fecha_inicio": self._formatear_fecha(inicio_global),
            "fecha_fin": self._formatear_fecha(fin_global),
            "duracion_total": duracion_total,
            "resumen": (
                f"El proyecto inicia el {self._formatear_fecha(inicio_global)} y finaliza el "
                f"{self._formatear_fecha(fin_global)}, con una duracion total de {duracion_total} dias."
            ),
            "interpretacion": (
                f"Se planificaron {len(ordenadas)} actividades: {conteo_estados['Pendiente']} pendientes, "
                f"{conteo_estados['En progreso']} en progreso y {conteo_estados['Finalizada']} finalizadas. "
                f"{con_precedencia} actividades tienen precedencia registrada."
            ),
            "conclusion": self._conclusion(ajustadas, duracion_total),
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

    def preparar_para_guardar(self, cronograma: dict[str, Any]) -> dict[str, Any]:
        return self._convertir_json(cronograma)

    def _leer_fecha(self, valor: str | date | datetime) -> datetime:
        if isinstance(valor, datetime):
            return valor.replace(hour=0, minute=0, second=0, microsecond=0)
        if isinstance(valor, date):
            return datetime.combine(valor, datetime.min.time())

        for formato in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                return datetime.strptime(str(valor).strip(), formato)
            except (TypeError, ValueError):
                continue

        return self._hoy()
    
    def _formatear_fecha(self, fecha: datetime) -> str:
        return fecha.strftime("%d/%m/%Y")
    
    def _estado(self, inicio: datetime, fin: datetime) -> str:
        hoy = self._hoy()
        if hoy < inicio:
            return "Pendiente"
        if hoy > fin:
            return "Finalizada"
        return "En progreso"

    def _hoy(self) -> datetime:
        return datetime.today().replace(hour=0, minute=0, second=0, microsecond=0)

    def _nombre_dependencia(self, dependencia_id: str, actividades: dict[str, dict[str, Any]]) -> str:
        if not dependencia_id:
            return "Sin dependencia"
        return actividades.get(dependencia_id, {}).get("nombre", "Sin dependencia")

    def _contar_estados(self, actividades: list[dict[str, Any]]) -> dict[str, int]:
        conteo = {"Pendiente": 0, "En progreso": 0, "Finalizada": 0}
        for actividad in actividades:
            estado = actividad.get("estado", "Pendiente")
            conteo[estado] = conteo.get(estado, 0) + 1
        return conteo

    def _conclusion(self, ajustadas: list[str], duracion_total: int) -> str:
        if ajustadas:
            nombres = ", ".join(ajustadas[:3])
            extra = " y otras actividades" if len(ajustadas) > 3 else ""
            return (
                f"El cronograma respeta las precedencias y reprogramo {nombres}{extra} para evitar traslapes. "
                f"La empresa debe reservar {duracion_total} dias calendario para completar el proyecto."
            )
        return (
            "El cronograma no requirio mover fechas por precedencias. "
            f"La empresa debe reservar {duracion_total} dias calendario para completar el proyecto."
        )

    def _convertir_json(self, valor: Any) -> Any:
        if isinstance(valor, datetime):
            return self._formatear_fecha(valor)
        if isinstance(valor, date):
            return self._formatear_fecha(datetime.combine(valor, datetime.min.time()))
        if isinstance(valor, dict):
            return {clave: self._convertir_json(item) for clave, item in valor.items() if not clave.endswith("_dt")}
        if isinstance(valor, list):
            return [self._convertir_json(item) for item in valor]
        return valor
