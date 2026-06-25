from __future__ import annotations

from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


class GeneradorPDF:
    def exportar(self, datos: dict[str, Any], ruta: Path, imagen_gantt: Path | None = None) -> Path:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        doc = SimpleDocTemplate(str(ruta), pagesize=letter, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=36)
        estilos = getSampleStyleSheet()
        elementos = []
        resultado = datos.get("ultimo_resultado", {})
        cronograma = datos.get("ultimo_cronograma", {})

        elementos.append(Paragraph("Sistema de Asignacion de Tareas y Proyectos", estilos["Title"]))
        elementos.append(Paragraph("Reporte profesional de optimizacion", estilos["Heading2"]))
        elementos.append(Spacer(1, 12))
        elementos.append(Paragraph("Resumen ejecutivo", estilos["Heading2"]))
        elementos.append(Paragraph(resultado.get("resumen", "No se ha calculado una asignacion."), estilos["BodyText"]))
        elementos.append(Paragraph(resultado.get("interpretacion", ""), estilos["BodyText"]))
        elementos.append(Spacer(1, 12))

        indicadores = [
            ["Indicador", "Valor"],
            ["Trabajadores registrados", len(datos.get("trabajadores", []))],
            ["Tareas registradas", len(datos.get("tareas", []))],
            ["Actividades del proyecto", len(datos.get("actividades", []))],
            ["Resultado total", f'{resultado.get("costo_total", 0):.2f}'],
            ["Duracion total", f'{cronograma.get("duracion_total", 0)} dias'],
        ]
        elementos.append(self._tabla(indicadores))
        elementos.append(Spacer(1, 16))

        asignaciones = resultado.get("asignaciones", [])
        if asignaciones:
            elementos.append(Paragraph("Mejor asignacion encontrada", estilos["Heading2"]))
            filas = [["Trabajador", "Tarea", "Valor"]]
            filas.extend([[item["trabajador"], item["tarea"], f'{item["valor"]:.2f}'] for item in asignaciones])
            elementos.append(self._tabla(filas))
            elementos.append(Spacer(1, 16))

        actividades = cronograma.get("actividades", [])
        if actividades:
            elementos.append(Paragraph("Resumen del proyecto", estilos["Heading2"]))
            elementos.append(Paragraph(cronograma.get("resumen", ""), estilos["BodyText"]))
            elementos.append(Paragraph(cronograma.get("interpretacion", ""), estilos["BodyText"]))
            elementos.append(Paragraph(cronograma.get("conclusion", ""), estilos["BodyText"]))
            elementos.append(Spacer(1, 8))
            filas = [["Actividad", "Inicio", "Fin", "Duracion", "Precedencia", "Estado"]]
            for actividad in actividades:
                filas.append(
                    [
                        actividad.get("nombre", ""),
                        actividad.get("fecha_inicio_calculada", actividad.get("fecha_inicio", "")),
                        actividad.get("fecha_fin", ""),
                        str(actividad.get("duracion", "")),
                        actividad.get("dependencia_nombre", "Sin dependencia"),
                        actividad.get("estado", ""),
                    ]
                )
            elementos.append(self._tabla(filas))
            elementos.append(Spacer(1, 16))

        if imagen_gantt and imagen_gantt.exists():
            elementos.append(Paragraph("Diagrama de Gantt", estilos["Heading2"]))
            elementos.append(Image(str(imagen_gantt), width=500, height=260))

        doc.build(elementos)
        return ruta

    def _tabla(self, filas: list[list[Any]]) -> Table:
        tabla = Table(filas, repeatRows=1)
        tabla.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )
        return tabla
