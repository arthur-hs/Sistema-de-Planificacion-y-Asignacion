from __future__ import annotations

from tkinter import messagebox, ttk

import customtkinter as ctk

from logica.algoritmo_asignacion import AlgoritmoAsignacion


class ModuloAsignacion(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#f8fafc", corner_radius=0)
        self.app = app
        self.algoritmo = AlgoritmoAsignacion()
        self.registro_editando: str | None = None
        self.trabajador_editando: str | None = None
        self.tarea_editando: str | None = None
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(3, weight=1)

        self._crear_encabezado()
        self._crear_formularios()
        self._crear_tablas()
        self._crear_resultados()

    def _crear_encabezado(self) -> None:
        ctk.CTkLabel(self, text="Asignacion de tareas", font=ctk.CTkFont(size=28, weight="bold")).grid(
            row=0, column=0, padx=26, pady=(24, 4), sticky="w", columnspan=2
        )
        ctk.CTkLabel(
            self,
            text="Registre personas, tareas y valores. El sistema calcula internamente la mejor combinacion.",
            text_color="#475569",
        ).grid(row=1, column=0, padx=26, pady=(0, 16), sticky="w", columnspan=2)

    def _crear_formularios(self) -> None:
        panel_personas = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        panel_personas.grid(row=2, column=0, padx=(26, 10), pady=8, sticky="nsew")
        panel_personas.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(panel_personas, text="Equipo y tareas", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 8), sticky="w", columnspan=2
        )
        self.nombre_trabajador = ctk.CTkEntry(panel_personas, placeholder_text="Nombre del trabajador")
        self.nombre_trabajador.grid(row=1, column=0, padx=18, pady=6, sticky="ew")
        ctk.CTkButton(panel_personas, text="Guardar trabajador", command=self.guardar_trabajador).grid(
            row=1, column=1, padx=18, pady=6, sticky="ew"
        )
        self.nombre_tarea = ctk.CTkEntry(panel_personas, placeholder_text="Nombre de la tarea")
        self.nombre_tarea.grid(row=2, column=0, padx=18, pady=6, sticky="ew")
        ctk.CTkButton(panel_personas, text="Guardar tarea", command=self.guardar_tarea).grid(
            row=2, column=1, padx=18, pady=6, sticky="ew"
        )

        busqueda = ctk.CTkEntry(panel_personas, placeholder_text="Buscar trabajador o tarea")
        busqueda.grid(row=3, column=0, padx=18, pady=(10, 16), sticky="ew")
        busqueda.bind("<KeyRelease>", lambda _e: self.actualizar(busqueda.get()))
        ctk.CTkButton(panel_personas, text="Limpiar seleccion", fg_color="#64748b", command=self.limpiar_personas).grid(
            row=3, column=1, padx=18, pady=(10, 16), sticky="ew"
        )

        panel_valores = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        panel_valores.grid(row=2, column=1, padx=(10, 26), pady=8, sticky="nsew")
        panel_valores.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(panel_valores, text="Valor de desempeno", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 8), sticky="w", columnspan=2
        )
        self.combo_trabajador = ctk.CTkComboBox(panel_valores, values=["Seleccione trabajador"])
        self.combo_trabajador.grid(row=1, column=0, padx=18, pady=6, sticky="ew")
        self.combo_tarea = ctk.CTkComboBox(panel_valores, values=["Seleccione tarea"])
        self.combo_tarea.grid(row=1, column=1, padx=18, pady=6, sticky="ew")
        self.valor = ctk.CTkEntry(panel_valores, placeholder_text="Costo, tiempo o eficiencia")
        self.valor.grid(row=2, column=0, padx=18, pady=6, sticky="ew")
        self.criterio = ctk.CTkOptionMenu(panel_valores, values=["Costo", "Tiempo", "Eficiencia"])
        self.criterio.grid(row=2, column=1, padx=18, pady=6, sticky="ew")
        ctk.CTkButton(panel_valores, text="Guardar valor", command=self.guardar_registro).grid(
            row=3, column=0, padx=18, pady=(10, 16), sticky="ew"
        )
        ctk.CTkButton(panel_valores, text="Calcular mejor asignacion", fg_color="#059669", command=self.calcular).grid(
            row=3, column=1, padx=18, pady=(10, 16), sticky="ew"
        )

    def _crear_tablas(self) -> None:
        panel = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        panel.grid(row=3, column=0, padx=(26, 10), pady=8, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(panel, text="Registros capturados", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 8), sticky="w"
        )
        self.tabla_registros = self._crear_tree(panel, ("trabajador", "tarea", "valor", "criterio"))
        self.tabla_registros.grid(row=1, column=0, padx=18, pady=(0, 10), sticky="nsew")
        self.tabla_registros.bind("<<TreeviewSelect>>", self.seleccionar_registro)
        acciones = ctk.CTkFrame(panel, fg_color="transparent")
        acciones.grid(row=2, column=0, padx=18, pady=(0, 14), sticky="ew")
        acciones.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(acciones, text="Editar seleccionado", command=self.cargar_registro).grid(row=0, column=0, padx=(0, 6), sticky="ew")
        ctk.CTkButton(acciones, text="Eliminar seleccionado", fg_color="#dc2626", command=self.eliminar_registro).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    def _crear_resultados(self) -> None:
        panel = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        panel.grid(row=3, column=1, padx=(10, 26), pady=8, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(3, weight=1)
        ctk.CTkLabel(panel, text="Resultado ejecutivo", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 4), sticky="w"
        )
        self.resumen = ctk.CTkLabel(panel, text="Aun no se ha calculado una asignacion.", wraplength=420, justify="left", text_color="#334155")
        self.resumen.grid(row=1, column=0, padx=18, pady=6, sticky="w")
        self.total = ctk.CTkLabel(panel, text="Total: 0.00", font=ctk.CTkFont(size=22, weight="bold"), text_color="#2563eb")
        self.total.grid(row=2, column=0, padx=18, pady=8, sticky="w")
        self.tabla_resultados = self._crear_tree(panel, ("trabajador", "tarea", "valor"))
        self.tabla_resultados.grid(row=3, column=0, padx=18, pady=(0, 16), sticky="nsew")

    def _crear_tree(self, parent, columnas: tuple[str, ...]) -> ttk.Treeview:
        estilo = ttk.Style()
        estilo.configure("Treeview", rowheight=30, font=("Segoe UI", 10))
        estilo.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        tree = ttk.Treeview(parent, columns=columnas, show="headings", height=7)
        for columna in columnas:
            tree.heading(columna, text=columna.capitalize())
            tree.column(columna, width=120, anchor="center")
        return tree

    def actualizar(self, filtro: str = "") -> None:
        datos = self.app.store.data
        trabajadores = datos["trabajadores"]
        tareas = datos["tareas"]
        self.combo_trabajador.configure(values=[item["nombre"] for item in trabajadores] or ["Seleccione trabajador"])
        self.combo_tarea.configure(values=[item["nombre"] for item in tareas] or ["Seleccione tarea"])

        self.tabla_registros.delete(*self.tabla_registros.get_children())
        texto = filtro.lower().strip()
        for registro in datos["registros"]:
            trabajador = self._nombre_por_id(trabajadores, registro["trabajador_id"])
            tarea = self._nombre_por_id(tareas, registro["tarea_id"])
            fila = (trabajador, tarea, f'{float(registro["valor"]):.2f}', registro.get("criterio", "Costo"))
            if not texto or texto in " ".join(fila).lower():
                self.tabla_registros.insert("", "end", iid=registro["id"], values=fila)

        resultado = datos.get("ultimo_resultado", {})
        self.resumen.configure(text=resultado.get("resumen", "Aun no se ha calculado una asignacion."))
        self.total.configure(text=f'Total: {float(resultado.get("costo_total", 0) or 0):.2f}')
        self.tabla_resultados.delete(*self.tabla_resultados.get_children())
        for item in resultado.get("asignaciones", []):
            self.tabla_resultados.insert("", "end", values=(item["trabajador"], item["tarea"], f'{item["valor"]:.2f}'))

    def guardar_trabajador(self) -> None:
        nombre = self.nombre_trabajador.get().strip()
        if not nombre:
            messagebox.showwarning("Dato requerido", "Escriba el nombre del trabajador.")
            return
        datos = self.app.store.data["trabajadores"]
        if self.trabajador_editando:
            self._actualizar_nombre(datos, self.trabajador_editando, nombre)
            self.trabajador_editando = None
        else:
            datos.append({"id": self.app.store.nuevo_id(), "nombre": nombre})
        self.nombre_trabajador.delete(0, "end")
        self.app.guardar_y_refrescar()
        self.actualizar()

    def guardar_tarea(self) -> None:
        nombre = self.nombre_tarea.get().strip()
        if not nombre:
            messagebox.showwarning("Dato requerido", "Escriba el nombre de la tarea.")
            return
        datos = self.app.store.data["tareas"]
        if self.tarea_editando:
            self._actualizar_nombre(datos, self.tarea_editando, nombre)
            self.tarea_editando = None
        else:
            datos.append({"id": self.app.store.nuevo_id(), "nombre": nombre})
        self.nombre_tarea.delete(0, "end")
        self.app.guardar_y_refrescar()
        self.actualizar()

    def guardar_registro(self) -> None:
        trabajador = self.combo_trabajador.get()
        tarea = self.combo_tarea.get()
        try:
            valor = float(self.valor.get())
            if valor < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Valor invalido", "Ingrese un numero positivo.")
            return

        trabajador_id = self._id_por_nombre(self.app.store.data["trabajadores"], trabajador)
        tarea_id = self._id_por_nombre(self.app.store.data["tareas"], tarea)
        if not trabajador_id or not tarea_id:
            messagebox.showwarning("Seleccion requerida", "Seleccione un trabajador y una tarea.")
            return

        registros = self.app.store.data["registros"]
        existente = self.registro_editando or self._registro_existente(trabajador_id, tarea_id)
        if existente:
            for registro in registros:
                if registro["id"] == existente:
                    registro.update({"trabajador_id": trabajador_id, "tarea_id": tarea_id, "valor": valor, "criterio": self.criterio.get()})
                    break
        else:
            registros.append(
                {
                    "id": self.app.store.nuevo_id(),
                    "trabajador_id": trabajador_id,
                    "tarea_id": tarea_id,
                    "valor": valor,
                    "criterio": self.criterio.get(),
                }
            )
        self.registro_editando = None
        self.valor.delete(0, "end")
        self.app.guardar_y_refrescar()
        self.actualizar()

    def calcular(self) -> None:
        datos = self.app.store.data
        resultado = self.algoritmo.resolver(datos["trabajadores"], datos["tareas"], datos["registros"], self.criterio.get())
        datos["ultimo_resultado"] = {
            "asignaciones": resultado.asignaciones,
            "costo_total": resultado.costo_total,
            "resumen": resultado.resumen,
            "interpretacion": resultado.interpretacion,
        }
        self.app.guardar_y_refrescar()
        self.actualizar()
        messagebox.showinfo("Asignacion calculada", resultado.resumen)

    def seleccionar_registro(self, _event=None) -> None:
        seleccion = self.tabla_registros.selection()
        self.registro_editando = seleccion[0] if seleccion else None

    def cargar_registro(self) -> None:
        if not self.registro_editando:
            messagebox.showinfo("Seleccione un registro", "Elija un registro de la tabla.")
            return
        registro = next((item for item in self.app.store.data["registros"] if item["id"] == self.registro_editando), None)
        if not registro:
            return
        self.combo_trabajador.set(self._nombre_por_id(self.app.store.data["trabajadores"], registro["trabajador_id"]))
        self.combo_tarea.set(self._nombre_por_id(self.app.store.data["tareas"], registro["tarea_id"]))
        self.valor.delete(0, "end")
        self.valor.insert(0, str(registro["valor"]))
        self.criterio.set(registro.get("criterio", "Costo"))

    def eliminar_registro(self) -> None:
        if not self.registro_editando:
            messagebox.showinfo("Seleccione un registro", "Elija un registro de la tabla.")
            return
        self.app.store.data["registros"] = [item for item in self.app.store.data["registros"] if item["id"] != self.registro_editando]
        self.registro_editando = None
        self.app.guardar_y_refrescar()
        self.actualizar()

    def limpiar_personas(self) -> None:
        self.nombre_trabajador.delete(0, "end")
        self.nombre_tarea.delete(0, "end")
        self.trabajador_editando = None
        self.tarea_editando = None

    def _registro_existente(self, trabajador_id: str, tarea_id: str) -> str | None:
        for registro in self.app.store.data["registros"]:
            if registro["trabajador_id"] == trabajador_id and registro["tarea_id"] == tarea_id:
                return registro["id"]
        return None

    def _nombre_por_id(self, coleccion: list[dict], item_id: str) -> str:
        return next((item["nombre"] for item in coleccion if item["id"] == item_id), "Sin registro")

    def _id_por_nombre(self, coleccion: list[dict], nombre: str) -> str | None:
        return next((item["id"] for item in coleccion if item["nombre"] == nombre), None)

    def _actualizar_nombre(self, coleccion: list[dict], item_id: str, nombre: str) -> None:
        for item in coleccion:
            if item["id"] == item_id:
                item["nombre"] = nombre
                break
