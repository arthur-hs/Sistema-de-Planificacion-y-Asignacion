from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from interfaz.modulo_asignacion import ModuloAsignacion
from interfaz.modulo_gantt import ModuloGantt
from logica.generador_excel import GeneradorExcel
from logica.generador_gantt import GeneradorGantt
from logica.generador_pdf import GeneradorPDF


APP_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = APP_DIR / "datos" / "datos.json"
REPORT_DIR = APP_DIR / "reportes"


class DataStore:
    def __init__(self, path: Path = DATA_PATH):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.data = self._cargar()

    def _cargar(self) -> dict:
        if not self.path.exists():
            datos = self._datos_base()
            self.guardar(datos)
            return datos
        try:
            with self.path.open("r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
            base = self._datos_base()
            base.update(datos)
            return base
        except json.JSONDecodeError:
            return self._datos_base()

    def _datos_base(self) -> dict:
        return {
            "trabajadores": [],
            "tareas": [],
            "registros": [],
            "actividades": [],
            "ultimo_resultado": {},
            "ultimo_cronograma": {},
        }

    def guardar(self, datos: dict | None = None) -> None:
        if datos is not None:
            self.data = datos
        with self.path.open("w", encoding="utf-8") as archivo:
            json.dump(self.data, archivo, indent=2, ensure_ascii=False)

    def nuevo_id(self) -> str:
        return uuid.uuid4().hex[:10]


class SistemaOptimizacionApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("Sistema de Asignacion de Tareas y Proyectos")
        self.geometry("1220x760")
        self.minsize(1060, 680)
        self.store = DataStore()
        self.generador_gantt = GeneradorGantt()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color="#0f172a")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(7, weight=1)

        self.contenedor = ctk.CTkFrame(self, fg_color="#f8fafc", corner_radius=0)
        self.contenedor.grid(row=0, column=1, sticky="nsew")
        self.contenedor.grid_columnconfigure(0, weight=1)
        self.contenedor.grid_rowconfigure(0, weight=1)

        self._crear_menu()
        self.dashboard = DashboardFrame(self.contenedor, self)
        self.modulo_asignacion = ModuloAsignacion(self.contenedor, self)
        self.modulo_gantt = ModuloGantt(self.contenedor, self)
        self.vistas = {
            "dashboard": self.dashboard,
            "asignacion": self.modulo_asignacion,
            "gantt": self.modulo_gantt,
        }
        self.mostrar_vista("dashboard")

    def _crear_menu(self) -> None:
        titulo = ctk.CTkLabel(
            self.sidebar,
            text="Optimizacion\nEmpresarial",
            text_color="white",
            font=ctk.CTkFont(size=24, weight="bold"),
            justify="left",
        )
        titulo.grid(row=0, column=0, padx=26, pady=(30, 18), sticky="w")

        subtitulo = ctk.CTkLabel(
            self.sidebar,
            text="Sistema profesional de\nasignacion y proyectos",
            text_color="#cbd5e1",
            justify="left",
            font=ctk.CTkFont(size=13),
        )
        subtitulo.grid(row=1, column=0, padx=26, pady=(0, 24), sticky="w")

        opciones = [
            ("Dashboard", "dashboard", "Inicio"),
            ("Asignacion", "asignacion", "Tareas"),
            ("Gantt", "gantt", "Proyecto"),
        ]
        for fila, (texto, clave, icono) in enumerate(opciones, start=2):
            boton = ctk.CTkButton(
                self.sidebar,
                text=f"{icono}   {texto}",
                height=44,
                anchor="w",
                fg_color="#1e293b",
                hover_color="#334155",
                command=lambda vista=clave: self.mostrar_vista(vista),
            )
            boton.grid(row=fila, column=0, padx=18, pady=6, sticky="ew")

        ctk.CTkButton(
            self.sidebar,
            text="Exportar PDF",
            height=40,
            fg_color="#2563eb",
            command=self.exportar_pdf,
        ).grid(row=5, column=0, padx=18, pady=(24, 6), sticky="ew")
        ctk.CTkButton(
            self.sidebar,
            text="Exportar Excel",
            height=40,
            fg_color="#059669",
            command=self.exportar_excel,
        ).grid(row=6, column=0, padx=18, pady=6, sticky="ew")

        pie = ctk.CTkLabel(self.sidebar, text="Modo profesional", text_color="#94a3b8")
        pie.grid(row=8, column=0, padx=26, pady=24, sticky="sw")

    def mostrar_vista(self, nombre: str) -> None:
        for vista in self.vistas.values():
            vista.grid_forget()
        vista = self.vistas[nombre]
        vista.grid(row=0, column=0, sticky="nsew")
        if hasattr(vista, "actualizar"):
            vista.actualizar()

    def guardar_y_refrescar(self) -> None:
        self.store.guardar()
        self.dashboard.actualizar()

    def exportar_pdf(self) -> None:
        cronograma = self._actualizar_cronograma_exportacion()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        imagen = REPORT_DIR / f"gantt_{timestamp}.png"
        imagen_generada = self.generador_gantt.crear_imagen(cronograma, imagen)
        ruta = REPORT_DIR / f"reporte_optimizacion_{timestamp}.pdf"
        GeneradorPDF().exportar(self.store.data, ruta, imagen_generada)
        messagebox.showinfo("Reporte generado", f"El PDF fue creado correctamente:\n{ruta}")

    def exportar_excel(self) -> None:
        self._actualizar_cronograma_exportacion()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        ruta = REPORT_DIR / f"reporte_optimizacion_{timestamp}.xlsx"
        GeneradorExcel().exportar(self.store.data, ruta)
        messagebox.showinfo("Reporte generado", f"El archivo Excel fue creado correctamente:\n{ruta}")

    def _actualizar_cronograma_exportacion(self) -> dict:
        cronograma = self.generador_gantt.calcular_cronograma(self.store.data.get("actividades", []))
        self.store.data["ultimo_cronograma"] = self.generador_gantt.preparar_para_guardar(cronograma)
        self.store.guardar()
        return cronograma


class DashboardFrame(ctk.CTkFrame):
    def __init__(self, parent, app: SistemaOptimizacionApp):
        super().__init__(parent, fg_color="#f8fafc", corner_radius=0)
        self.app = app
        self.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.titulo = ctk.CTkLabel(self, text="Dashboard principal", font=ctk.CTkFont(size=28, weight="bold"))
        self.titulo.grid(row=0, column=0, padx=26, pady=(24, 8), sticky="w", columnspan=4)
        self.subtitulo = ctk.CTkLabel(
            self,
            text="Vista ejecutiva del equipo, tareas, costos y avance del proyecto.",
            text_color="#475569",
        )
        self.subtitulo.grid(row=1, column=0, padx=26, pady=(0, 18), sticky="w", columnspan=4)

        self.tarjetas: dict[str, ctk.CTkLabel] = {}
        self.chart_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        self.chart_frame.grid(row=3, column=0, columnspan=4, padx=26, pady=20, sticky="nsew")
        self.chart_frame.grid_columnconfigure(0, weight=1)
        self.chart_frame.grid_rowconfigure(0, weight=1)
        self.canvas = None

    def actualizar(self) -> None:
        datos = self.app.store.data
        cronograma = self.app.generador_gantt.calcular_cronograma(datos.get("actividades", []))
        datos["ultimo_cronograma"] = self.app.generador_gantt.preparar_para_guardar(cronograma)
        metricas = {
            "Trabajadores": len(datos.get("trabajadores", [])),
            "Tareas": len(datos.get("tareas", [])),
            "Actividades": len(datos.get("actividades", [])),
            "Duracion total": f'{cronograma.get("duracion_total", 0)} dias',
        }
        for indice, (nombre, valor) in enumerate(metricas.items()):
            if nombre not in self.tarjetas:
                tarjeta = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
                tarjeta.grid(row=2, column=indice, padx=(26 if indice == 0 else 8, 26 if indice == 3 else 8), pady=8, sticky="ew")
                ctk.CTkLabel(tarjeta, text=nombre, text_color="#64748b", font=ctk.CTkFont(size=13)).pack(anchor="w", padx=18, pady=(16, 2))
                etiqueta = ctk.CTkLabel(tarjeta, text=str(valor), text_color="#0f172a", font=ctk.CTkFont(size=25, weight="bold"))
                etiqueta.pack(anchor="w", padx=18, pady=(0, 16))
                self.tarjetas[nombre] = etiqueta
            self.tarjetas[nombre].configure(text=str(valor))
        self._dibujar_grafica(datos, cronograma)

    def _dibujar_grafica(self, datos: dict, cronograma: dict) -> None:
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
        resultado = datos.get("ultimo_resultado", {})
        valores = [
            len(datos.get("trabajadores", [])),
            len(datos.get("tareas", [])),
            len(datos.get("actividades", [])),
            float(resultado.get("costo_total", 0) or 0),
            float(cronograma.get("duracion_total", 0) or 0),
        ]
        etiquetas = ["Trab.", "Tareas", "Act.", "Total", "Dias"]
        fig, ax = plt.subplots(figsize=(8.8, 3.5))
        ax.bar(etiquetas, valores, color=["#2563eb", "#059669", "#7c3aed", "#f59e0b", "#0ea5e9"])
        ax.set_title("Indicadores generales", fontsize=13, fontweight="bold")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.2)
        fig.tight_layout()
        self.canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        plt.close(fig)
