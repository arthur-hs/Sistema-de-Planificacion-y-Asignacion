from __future__ import annotations

from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk
from tkcalendar import DateEntry
import customtkinter as ctk
from PIL import Image

from logica.generador_gantt import GeneradorGantt


class ModuloGantt(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#f8fafc", corner_radius=0)
        self.app = app
        self.generador = GeneradorGantt()
        self.actividad_editando: str | None = None
        self.imagen_actual = None
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(3, weight=1)

        self._crear_encabezado()
        self._crear_formulario()
        self._crear_tabla()
        self._crear_vista_gantt()

    def _crear_encabezado(self) -> None:
        ctk.CTkLabel(self, text="Gestor de proyecto", font=ctk.CTkFont(size=28, weight="bold")).grid(
            row=0, column=0, padx=26, pady=(24, 4), sticky="w", columnspan=2
        )
        ctk.CTkLabel(
            self,
            text="Organice actividades, dependencias y duracion. El calendario se calcula automaticamente.",
            text_color="#475569",
        ).grid(row=1, column=0, padx=26, pady=(0, 16), sticky="w", columnspan=2)

    def _crear_formulario(self) -> None:
        panel = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        panel.grid(row=2, column=0, padx=(26, 10), pady=8, sticky="nsew")
        panel.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(panel, text="Nueva actividad", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 8), sticky="w", columnspan=2
        )
        self.nombre = ctk.CTkEntry(panel, placeholder_text="Nombre de la actividad")
        self.nombre.grid(row=1, column=0, padx=18, pady=6, sticky="ew", columnspan=2)
        self.fecha_inicio = DateEntry(panel, date_pattern="dd/mm/yyyy", width=18)
        self.fecha_inicio.grid(row=2, column=0, padx=18, pady=6, sticky="ew")
        self.duracion = ctk.CTkEntry(panel, placeholder_text="Duracion en dias")
        self.duracion.grid(row=2, column=1, padx=18, pady=6, sticky="ew")
        self.dependencia = ctk.CTkComboBox(panel, values=["Sin dependencia"])
        self.dependencia.grid(row=3, column=0, padx=18, pady=6, sticky="ew", columnspan=2)
        ctk.CTkButton(panel, text="Guardar actividad", command=self.guardar_actividad).grid(
            row=4, column=0, padx=18, pady=(10, 16), sticky="ew"
        )
        ctk.CTkButton(panel, text="Actualizar diagrama", fg_color="#059669", command=self.actualizar).grid(
            row=4, column=1, padx=18, pady=(10, 16), sticky="ew"
        )

        resumen_panel = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        resumen_panel.grid(row=2, column=1, padx=(10, 26), pady=8, sticky="nsew")
        resumen_panel.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(resumen_panel, text="Resumen del proyecto", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 6), sticky="w"
        )
        self.resumen = ctk.CTkLabel(resumen_panel, text="Registre actividades para ver el resumen.", wraplength=480, justify="left", text_color="#334155")
        self.resumen.grid(row=1, column=0, padx=18, pady=6, sticky="w")
        self.duracion_total = ctk.CTkLabel(resumen_panel, text="Duracion total: 0 dias", font=ctk.CTkFont(size=22, weight="bold"), text_color="#2563eb")
        self.duracion_total.grid(row=2, column=0, padx=18, pady=(8, 16), sticky="w")

    def _crear_tabla(self) -> None:
        panel = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        panel.grid(row=3, column=0, padx=(26, 10), pady=8, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(panel, text="Actividades registradas", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 8), sticky="w"
        )
        columnas = ("actividad", "inicio", "fin", "duracion", "precedencia", "estado")
        self.tabla = ttk.Treeview(panel, columns=columnas, show="headings", height=9)
        for columna in columnas:
            self.tabla.heading(columna, text=columna.capitalize())
            self.tabla.column(columna, width=98, anchor="center")
        self.tabla.grid(row=1, column=0, padx=18, pady=(0, 10), sticky="nsew")
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        acciones = ctk.CTkFrame(panel, fg_color="transparent")
        acciones.grid(row=2, column=0, padx=18, pady=(0, 14), sticky="ew")
        acciones.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(acciones, text="Editar seleccionado", command=self.cargar).grid(row=0, column=0, padx=(0, 6), sticky="ew")
        ctk.CTkButton(acciones, text="Eliminar seleccionado", fg_color="#dc2626", command=self.eliminar).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    def _crear_vista_gantt(self) -> None:
        self.panel_gantt = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        self.panel_gantt.grid(row=3, column=1, padx=(10, 26), pady=8, sticky="nsew")
        self.panel_gantt.grid_columnconfigure(0, weight=1)
        self.panel_gantt.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(self.panel_gantt, text="Diagrama de Gantt", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 8), sticky="w"
        )
        self.imagen_label = ctk.CTkLabel(self.panel_gantt, text="El diagrama aparecera aqui.", text_color="#64748b")
        self.imagen_label.grid(row=1, column=0, padx=18, pady=(0, 16), sticky="nsew")

    def actualizar(self) -> None:
        actividades = self.app.store.data["actividades"]
        opciones = ["Sin dependencia"] + [actividad["nombre"] for actividad in actividades]
        self.dependencia.configure(values=opciones)

        cronograma = self.generador.calcular_cronograma(actividades)
        self.app.store.data["ultimo_cronograma"] = self.generador.preparar_para_guardar(cronograma)
        self.app.store.guardar()
        self.resumen.configure(text=cronograma.get("resumen", "No hay actividades registradas."))
        self.duracion_total.configure(text=f'Duracion total: {cronograma.get("duracion_total", 0)} dias')

        self.tabla.delete(*self.tabla.get_children())
        for actividad in cronograma.get("actividades", []):
            self.tabla.insert(
                "",
                "end",
                iid=actividad["id"],
                values=(
                    actividad["nombre"],
                    actividad.get("fecha_inicio_calculada", actividad.get("fecha_inicio", "")),
                    actividad.get("fecha_fin", ""),
                    actividad.get("duracion", ""),
                    actividad.get("dependencia_nombre", "Sin dependencia"),
                    actividad.get("estado", ""),
                ),
            )
        self._mostrar_imagen(cronograma)

    def guardar_actividad(self) -> None:
        nombre = self.nombre.get().strip()
        try:
            fecha = self.fecha_inicio.get_date().strftime("%d/%m/%Y")
            duracion = int(self.duracion.get())
            if duracion <= 0:
                raise ValueError
        except (TypeError, ValueError):
            messagebox.showwarning("Datos invalidos", "Seleccione una fecha del calendario y use duracion mayor que cero.")
            return
        if not nombre:
            messagebox.showwarning("Dato requerido", "Escriba el nombre de la actividad.")
            return

        dependencia_id = self._id_por_nombre(self.dependencia.get())
        actividad = {
            "id": self.actividad_editando or self.app.store.nuevo_id(),
            "nombre": nombre,
            "fecha_inicio": fecha,
            "duracion": duracion,
            "dependencia_id": dependencia_id,
        }
        if self.actividad_editando:
            self.app.store.data["actividades"] = [
                actividad if item["id"] == self.actividad_editando else item for item in self.app.store.data["actividades"]
            ]
        else:
            self.app.store.data["actividades"].append(actividad)

        self.actividad_editando = None
        self._limpiar_formulario()
        self.app.guardar_y_refrescar()
        self.actualizar()

    def seleccionar(self, _event=None) -> None:
        seleccion = self.tabla.selection()
        self.actividad_editando = seleccion[0] if seleccion else None

    def cargar(self) -> None:
        if not self.actividad_editando:
            messagebox.showinfo("Seleccione una actividad", "Elija una actividad de la tabla.")
            return
        actividad = next((item for item in self.app.store.data["actividades"] if item["id"] == self.actividad_editando), None)
        if not actividad:
            return
        self.nombre.delete(0, "end")
        self.nombre.insert(0, actividad["nombre"])
        self.fecha_inicio.set_date(self._leer_fecha(actividad["fecha_inicio"]))
        self.duracion.delete(0, "end")
        self.duracion.insert(0, str(actividad["duracion"]))
        self.dependencia.set(self._nombre_por_id(actividad.get("dependencia_id", "")) or "Sin dependencia")

    def eliminar(self) -> None:
        if not self.actividad_editando:
            messagebox.showinfo("Seleccione una actividad", "Elija una actividad de la tabla.")
            return
        self.app.store.data["actividades"] = [item for item in self.app.store.data["actividades"] if item["id"] != self.actividad_editando]
        for actividad in self.app.store.data["actividades"]:
            if actividad.get("dependencia_id") == self.actividad_editando:
                actividad["dependencia_id"] = ""
        self.actividad_editando = None
        self.app.guardar_y_refrescar()
        self.actualizar()

    def _mostrar_imagen(self, cronograma: dict) -> None:
        ruta = Path(__file__).resolve().parents[1] / "reportes" / "gantt_preview.png"
        imagen = self.generador.crear_imagen(cronograma, ruta)
        if not imagen:
            self.imagen_label.configure(image=None, text="El diagrama aparecera aqui.")
            return
        pil_image = Image.open(imagen)
        pil_image.thumbnail((560, 360))
        self.imagen_actual = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=pil_image.size)
        self.imagen_label.configure(image=self.imagen_actual, text="")

    def _limpiar_formulario(self) -> None:
        self.nombre.delete(0, "end")
        self.fecha_inicio.set_date(datetime.today())
        self.duracion.delete(0, "end")
        self.dependencia.set("Sin dependencia")

    def _id_por_nombre(self, nombre: str) -> str:
        if nombre == "Sin dependencia":
            return ""
        return next((item["id"] for item in self.app.store.data["actividades"] if item["nombre"] == nombre), "")

    def _nombre_por_id(self, actividad_id: str) -> str:
        return next((item["nombre"] for item in self.app.store.data["actividades"] if item["id"] == actividad_id), "")

    def _leer_fecha(self, valor: str) -> datetime:
        for formato in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                return datetime.strptime(valor, formato)
            except (TypeError, ValueError):
                continue
        return datetime.today()
