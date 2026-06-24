from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


class GeneradorExcel:
    def exportar(self, datos: dict[str, Any], ruta: Path) -> Path:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        resultado = datos.get("ultimo_resultado", {})
        cronograma = datos.get("ultimo_cronograma", {})

        with pd.ExcelWriter(ruta, engine="openpyxl") as writer:
            pd.DataFrame(datos.get("trabajadores", [])).to_excel(writer, sheet_name="Trabajadores", index=False)
            pd.DataFrame(datos.get("tareas", [])).to_excel(writer, sheet_name="Tareas", index=False)
            pd.DataFrame(datos.get("registros", [])).to_excel(writer, sheet_name="Valores", index=False)
            pd.DataFrame(resultado.get("asignaciones", [])).to_excel(writer, sheet_name="Asignacion Optima", index=False)

            actividades = cronograma.get("actividades", datos.get("actividades", []))
            filas_actividades = [
                {
                    "Actividad": item.get("nombre"),
                    "Inicio": item.get("fecha_inicio_calculada", item.get("fecha_inicio")),
                    "Fin": item.get("fecha_fin", ""),
                    "Duracion": item.get("duracion"),
                    "Estado": item.get("estado", ""),
                }
                for item in actividades
            ]
            pd.DataFrame(filas_actividades).to_excel(writer, sheet_name="Proyecto", index=False)

            resumen = pd.DataFrame(
                [
                    {"Indicador": "Trabajadores", "Valor": len(datos.get("trabajadores", []))},
                    {"Indicador": "Tareas", "Valor": len(datos.get("tareas", []))},
                    {"Indicador": "Actividades", "Valor": len(datos.get("actividades", []))},
                    {"Indicador": "Resultado total", "Valor": resultado.get("costo_total", 0)},
                    {"Indicador": "Duracion total del proyecto", "Valor": cronograma.get("duracion_total", 0)},
                ]
            )
            resumen.to_excel(writer, sheet_name="Resumen Ejecutivo", index=False)

            for hoja in writer.book.worksheets:
                self._dar_formato(hoja)

        return ruta

    def _dar_formato(self, hoja) -> None:
        encabezado = PatternFill("solid", fgColor="1F4E79")
        for celda in hoja[1]:
            celda.font = Font(color="FFFFFF", bold=True)
            celda.fill = encabezado
            celda.alignment = Alignment(horizontal="center")

        for columna in hoja.columns:
            maximo = 12
            letra = get_column_letter(columna[0].column)
            for celda in columna:
                maximo = max(maximo, len(str(celda.value or "")) + 2)
            hoja.column_dimensions[letra].width = min(maximo, 42)
