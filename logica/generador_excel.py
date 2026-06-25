from __future__ import annotations

from datetime import datetime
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
                    "Precedencia": item.get("dependencia_nombre", "Sin dependencia"),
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
                    {"Indicador": "Inicio del proyecto", "Valor": cronograma.get("fecha_inicio", "")},
                    {"Indicador": "Fin del proyecto", "Valor": cronograma.get("fecha_fin", "")},
                    {"Indicador": "Interpretacion Gantt", "Valor": cronograma.get("interpretacion", "")},
                    {"Indicador": "Conclusion Gantt", "Valor": cronograma.get("conclusion", "")},
                ]
            )
            resumen.to_excel(writer, sheet_name="Resumen Ejecutivo", index=False)

            for hoja in writer.book.worksheets:
                self._dar_formato(hoja)
            self._crear_gantt_visual(writer.book, actividades)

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

    def _crear_gantt_visual(self, libro, actividades: list[dict[str, Any]]) -> None:
        if "Gantt Visual" in libro.sheetnames:
            del libro["Gantt Visual"]
        hoja = libro.create_sheet("Gantt Visual")
        encabezado = PatternFill("solid", fgColor="1F4E79")
        barra = PatternFill("solid", fgColor="2563EB")
        pendiente = PatternFill("solid", fgColor="64748B")
        progreso = PatternFill("solid", fgColor="0EA5E9")
        finalizada = PatternFill("solid", fgColor="16A34A")
        colores_estado = {
            "Pendiente": pendiente,
            "En progreso": progreso,
            "Finalizada": finalizada,
        }

        hoja.append(["Actividad", "Precedencia", "Estado"])
        if not actividades:
            hoja.append(["Sin actividades registradas", "", ""])
            self._dar_formato(hoja)
            return

        fechas = []
        for actividad in actividades:
            inicio = actividad.get("fecha_inicio_dt") or self._leer_fecha(actividad.get("fecha_inicio_calculada", ""))
            fin = actividad.get("fecha_fin_dt") or self._leer_fecha(actividad.get("fecha_fin", ""))
            fechas.append((inicio, fin))

        inicio_global = min(inicio for inicio, _fin in fechas)
        fin_global = max(fin for _inicio, fin in fechas)
        total_dias = (fin_global - inicio_global).days + 1

        for offset in range(total_dias):
            celda = hoja.cell(row=1, column=4 + offset)
            celda.value = inicio_global + pd.Timedelta(days=offset)
            celda.number_format = "dd/mm"

        for fila, actividad in enumerate(actividades, start=2):
            inicio = actividad.get("fecha_inicio_dt") or self._leer_fecha(actividad.get("fecha_inicio_calculada", ""))
            fin = actividad.get("fecha_fin_dt") or self._leer_fecha(actividad.get("fecha_fin", ""))
            hoja.cell(row=fila, column=1, value=actividad.get("nombre", ""))
            hoja.cell(row=fila, column=2, value=actividad.get("dependencia_nombre", "Sin dependencia"))
            hoja.cell(row=fila, column=3, value=actividad.get("estado", ""))
            relleno = colores_estado.get(actividad.get("estado", ""), barra)
            for offset in range(total_dias):
                fecha = inicio_global + pd.Timedelta(days=offset)
                if inicio <= fecha <= fin:
                    celda = hoja.cell(row=fila, column=4 + offset)
                    celda.fill = relleno
                    celda.value = " "

        for celda in hoja[1]:
            celda.font = Font(color="FFFFFF", bold=True)
            celda.fill = encabezado
            celda.alignment = Alignment(horizontal="center")

        hoja.freeze_panes = "D2"
        hoja.column_dimensions["A"].width = 28
        hoja.column_dimensions["B"].width = 24
        hoja.column_dimensions["C"].width = 16
        for columna in range(4, 4 + total_dias):
            hoja.column_dimensions[get_column_letter(columna)].width = 5
        for fila in hoja.iter_rows():
            for celda in fila:
                celda.alignment = Alignment(horizontal="center", vertical="center")

    def _leer_fecha(self, valor: Any) -> datetime:
        if isinstance(valor, datetime):
            return valor
        for formato in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                return datetime.strptime(str(valor), formato)
            except (TypeError, ValueError):
                continue
        return datetime.today()
