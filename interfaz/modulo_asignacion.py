from __future__ import annotations

from datetime import datetime
from tkinter import messagebox, ttk

import customtkinter as ctk

from logica.algoritmo_asignacion import AlgoritmoAsignacion


class ModuloAsignacion(ctk.CTkScrollableFrame):
    def __init__(self, parent, app):
        super().__init__(
            parent,
            fg_color="#f8fafc",
            corner_radius=0,
            scrollbar_button_color="#94a3b8",
            scrollbar_button_hover_color="#64748b",
        )
        self.app = app
        self.algoritmo = AlgoritmoAsignacion()
        self.registro_editando: str | None = None
        self.trabajador_editando: str | None = None
        self.tarea_editando: str | None = None
        self.trabajador_seleccionado: str | None = None
        self.tarea_seleccionada: str | None = None
        self._configurar_estilos_tablas()
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(3, weight=1)

        self._crear_encabezado()
        self._crear_formularios()
        self._crear_tablas()
        self._crear_resultados()
        self._registrar_scroll_pagina(self)
        self._parent_canvas.bind("<MouseWheel>", self._scroll_pagina)
        self._parent_canvas.bind("<Button-4>", self._scroll_pagina)
        self._parent_canvas.bind("<Button-5>", self._scroll_pagina)

    def _scroll_pagina(self, event) -> str:
        if getattr(event, "num", None) == 4:
            self._parent_canvas.yview_scroll(-3, "units")
        elif getattr(event, "num", None) == 5:
            self._parent_canvas.yview_scroll(3, "units")
        elif event.delta:
            self._parent_canvas.yview_scroll(int(-3 * (event.delta / 120)), "units")
        return "break"

    def _registrar_scroll_pagina(self, widget) -> None:
        widget.bind("<MouseWheel>", self._scroll_pagina, add="+")
        widget.bind("<Button-4>", self._scroll_pagina, add="+")
        widget.bind("<Button-5>", self._scroll_pagina, add="+")
        for hijo in widget.winfo_children():
            self._registrar_scroll_pagina(hijo)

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
        panel_personas.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(panel_personas, text="Equipo y tareas", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 8), sticky="w", columnspan=2
        )
        self.codigo_trabajador = ctk.CTkEntry(panel_personas, placeholder_text="Codigo")
        self.codigo_trabajador.grid(row=1, column=0, padx=(18, 6), pady=6, sticky="ew")
        self.nombre_trabajador = ctk.CTkEntry(panel_personas, placeholder_text="Nombre del trabajador")
        self.nombre_trabajador.grid(row=1, column=1, padx=6, pady=6, sticky="ew")
        ctk.CTkButton(panel_personas, text="Guardar trabajador", command=self.guardar_trabajador).grid(
            row=1, column=2, padx=(6, 18), pady=6, sticky="ew"
        )
        self.codigo_tarea = ctk.CTkEntry(panel_personas, placeholder_text="Codigo")
        self.codigo_tarea.grid(row=2, column=0, padx=(18, 6), pady=6, sticky="ew")
        self.nombre_tarea = ctk.CTkEntry(panel_personas, placeholder_text="Nombre de la tarea")
        self.nombre_tarea.grid(row=2, column=1, padx=6, pady=6, sticky="ew")
        ctk.CTkButton(panel_personas, text="Guardar tarea", command=self.guardar_tarea).grid(
            row=2, column=2, padx=(6, 18), pady=6, sticky="ew"
        )

        busqueda = ctk.CTkEntry(panel_personas, placeholder_text="Buscar trabajador o tarea")
        busqueda.grid(row=3, column=0, padx=18, pady=(10, 16), sticky="ew", columnspan=2)
        busqueda.bind("<KeyRelease>", lambda _e: self.actualizar(busqueda.get()))
        ctk.CTkButton(panel_personas, text="Limpiar seleccion", fg_color="#64748b", command=self.limpiar_personas).grid(
            row=3, column=2, padx=(6, 18), pady=(10, 16), sticky="ew"
        )
        listas = ctk.CTkFrame(panel_personas, fg_color="transparent")
        listas.grid(row=4, column=0, columnspan=3, padx=18, pady=(0, 16), sticky="nsew")
        listas.grid_columnconfigure((0, 1), weight=1)

        bloque_trabajadores = ctk.CTkFrame(listas, fg_color="transparent")
        bloque_trabajadores.grid(row=0, column=0, padx=(0, 6), sticky="nsew")
        bloque_trabajadores.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(bloque_trabajadores, text="Trabajadores guardados", text_color="#334155").grid(
            row=0, column=0, sticky="w"
        )
        self.tabla_trabajadores = self._crear_tree_simple(bloque_trabajadores)
        self.tabla_trabajadores.grid(row=1, column=0, pady=4, sticky="nsew")
        self.tabla_trabajadores.bind("<<TreeviewSelect>>", self.seleccionar_trabajador)
        ctk.CTkButton(
            bloque_trabajadores,
            text="Eliminar trabajador",
            fg_color="#dc2626",
            command=self.eliminar_trabajador,
        ).grid(row=2, column=0, sticky="ew")

        bloque_tareas = ctk.CTkFrame(listas, fg_color="transparent")
        bloque_tareas.grid(row=0, column=1, padx=(6, 0), sticky="nsew")
        bloque_tareas.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(bloque_tareas, text="Tareas guardadas", text_color="#334155").grid(row=0, column=0, sticky="w")
        self.tabla_tareas = self._crear_tree_simple(bloque_tareas)
        self.tabla_tareas.grid(row=1, column=0, pady=4, sticky="nsew")
        self.tabla_tareas.bind("<<TreeviewSelect>>", self.seleccionar_tarea)
        ctk.CTkButton(
            bloque_tareas,
            text="Eliminar tarea",
            fg_color="#dc2626",
            command=self.eliminar_tarea,
        ).grid(row=2, column=0, sticky="ew")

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
        self.criterio = ctk.CTkOptionMenu(
            panel_valores,
            values=["Costo", "Tiempo", "Eficiencia"],
            command=lambda _valor: self.actualizar(),
        )
        self.criterio.grid(row=2, column=1, padx=18, pady=6, sticky="ew")
        ctk.CTkButton(panel_valores, text="Guardar valor", command=self.guardar_registro).grid(
            row=3, column=0, padx=18, pady=(10, 16), sticky="ew"
        )
        ctk.CTkButton(panel_valores, text="Calcular mejor asignacion", fg_color="#059669", command=self.calcular).grid(
            row=3, column=1, padx=18, pady=(10, 16), sticky="ew"
        )
        ctk.CTkButton(panel_valores, text="Cargar ejemplo", fg_color="#7c3aed", command=self.cargar_ejemplo).grid(
            row=4, column=0, padx=18, pady=(0, 16), sticky="ew"
        )
        ctk.CTkButton(panel_valores, text="Limpiar asignacion", fg_color="#dc2626", command=self.limpiar_asignacion).grid(
            row=4, column=1, padx=18, pady=(0, 16), sticky="ew"
        )
        self.info_criterio = ctk.CTkLabel(panel_valores, text="", text_color="#1d4ed8", justify="left")
        self.info_criterio.grid(row=5, column=0, padx=18, pady=(0, 4), sticky="w", columnspan=2)
        self.progreso = ctk.CTkLabel(
            panel_valores,
            text="",
            text_color="#047857",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.progreso.grid(row=6, column=0, padx=18, pady=(0, 4), sticky="w", columnspan=2)
        ctk.CTkButton(panel_valores, text="Ver faltantes", fg_color="#64748b", command=self.ver_faltantes).grid(
            row=7, column=0, padx=18, pady=(4, 16), sticky="ew", columnspan=2
        )

    def _crear_tablas(self) -> None:
        panel = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        panel.grid(row=3, column=0, padx=(26, 10), pady=8, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=0)
        panel.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(panel, text="Registros capturados", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 8), sticky="w"
        )
        self.tabla_registros = self._crear_tree(panel, ("trabajador", "tarea", "valor", "criterio"))
        self.tabla_registros.grid(row=1, column=0, padx=(18, 0), pady=(0, 10), sticky="nsew")
        self._agregar_scroll_vertical(panel, self.tabla_registros, row=1)
        self.tabla_registros.bind("<<TreeviewSelect>>", self.seleccionar_registro)
        acciones = ctk.CTkFrame(panel, fg_color="transparent")
        acciones.grid(row=2, column=0, padx=18, pady=(0, 14), sticky="ew")
        acciones.grid_columnconfigure((0, 1, 2), weight=1)
        ctk.CTkButton(acciones, text="Editar seleccionado", command=self.cargar_registro).grid(row=0, column=0, padx=(0, 6), sticky="ew")
        ctk.CTkButton(acciones, text="Eliminar seleccionado", fg_color="#dc2626", command=self.eliminar_registro).grid(row=0, column=1, padx=6, sticky="ew")
        ctk.CTkButton(acciones, text="Eliminar registros", fg_color="#b91c1c", command=self.eliminar_registros).grid(row=0, column=2, padx=(6, 0), sticky="ew")

    def _crear_resultados(self) -> None:
        panel = ctk.CTkFrame(self, fg_color="white", corner_radius=8)
        panel.grid(row=3, column=1, padx=(10, 26), pady=8, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=0)
        panel.grid_rowconfigure(4, weight=1)
        ctk.CTkLabel(panel, text="Resultado ejecutivo", font=ctk.CTkFont(size=18, weight="bold")).grid(
            row=0, column=0, padx=18, pady=(16, 4), sticky="w"
        )
        self.resumen = ctk.CTkLabel(panel, text="Aun no se ha calculado una asignacion.", wraplength=420, justify="left", text_color="#334155")
        self.resumen.grid(row=1, column=0, padx=18, pady=6, sticky="w")
        self.total = ctk.CTkLabel(panel, text="Total: 0.00", font=ctk.CTkFont(size=24, weight="bold"), text_color="#1d4ed8")
        self.total.grid(row=2, column=0, padx=18, pady=8, sticky="w")
        ctk.CTkLabel(panel, text="Historial de calculos", text_color="#334155", font=ctk.CTkFont(weight="bold")).grid(
            row=3, column=0, padx=18, pady=(0, 4), sticky="w"
        )
        self.tabla_historial = self._crear_tree(panel, ("fecha", "criterio", "total"), height=3)
        self.tabla_historial.grid(row=4, column=0, padx=18, pady=(0, 10), sticky="nsew")
        ctk.CTkLabel(panel, text="Asignacion optima", text_color="#334155", font=ctk.CTkFont(weight="bold")).grid(
            row=5, column=0, padx=18, pady=(0, 4), sticky="w"
        )
        self.tabla_resultados = self._crear_tree(panel, ("trabajador", "tarea", "valor"), height=4)
        self.tabla_resultados.grid(row=6, column=0, padx=18, pady=(0, 16), sticky="nsew")

    def _crear_tree(self, parent, columnas: tuple[str, ...], height: int = 7) -> ttk.Treeview:
        tree = ttk.Treeview(parent, columns=columnas, show="headings", height=height, style="Asignacion.Treeview")
        anchos = {
            "trabajador": 220,
            "tarea": 220,
            "valor": 90,
            "criterio": 90,
            "fecha": 170,
            "total": 100,
        }
        alineaciones = {
            "trabajador": "w",
            "tarea": "w",
            "valor": "center",
            "criterio": "center",
        }
        for columna in columnas:
            tree.heading(columna, text=columna.capitalize())
            tree.column(columna, width=anchos.get(columna, 120), anchor=alineaciones.get(columna, "center"))
        self._activar_scroll_mouse(tree)
        tree.tag_configure("par", background="#ffffff")
        tree.tag_configure("impar", background="#eaf2ff")
        return tree

    def _agregar_scroll_vertical(self, parent, tree: ttk.Treeview, row: int, pady=(0, 10)) -> None:
        scroll = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        scroll.grid(row=row, column=1, padx=(0, 18), pady=pady, sticky="ns")
        tree.configure(yscrollcommand=scroll.set)

    def _activar_scroll_mouse(self, tree: ttk.Treeview) -> None:
        tree.bind("<MouseWheel>", self._scroll_pagina, add="+")
        tree.bind("<Button-4>", self._scroll_pagina, add="+")
        tree.bind("<Button-5>", self._scroll_pagina, add="+")

    def _crear_tree_simple(self, parent) -> ttk.Treeview:
        tree = ttk.Treeview(parent, columns=("codigo", "nombre"), show="headings", height=4, style="Asignacion.Treeview")
        tree.heading("codigo", text="Codigo")
        tree.heading("nombre", text="Nombre")
        tree.column("codigo", width=70, anchor="center")
        tree.column("nombre", width=155, anchor="w")
        self._activar_scroll_mouse(tree)
        tree.tag_configure("par", background="#ffffff")
        tree.tag_configure("impar", background="#eaf2ff")
        return tree

    def _tag_fila(self, indice: int) -> str:
        return "par" if indice % 2 == 0 else "impar"

    def _configurar_estilos_tablas(self) -> None:
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure(
            "Asignacion.Treeview",
            background="#ffffff",
            foreground="#0f172a",
            fieldbackground="#ffffff",
            rowheight=30,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        estilo.configure(
            "Asignacion.Treeview.Heading",
            background="#e2e8f0",
            foreground="#0f172a",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )
        estilo.map(
            "Asignacion.Treeview",
            background=[("selected", "#bfdbfe")],
            foreground=[("selected", "#0f172a")],
        )

    def actualizar(self, filtro: str = "") -> None:
        datos = self.app.store.data
        trabajadores = datos["trabajadores"]
        tareas = datos["tareas"]
        self.combo_trabajador.configure(values=[self._etiqueta(item) for item in trabajadores] or ["Seleccione trabajador"])
        self.combo_tarea.configure(values=[self._etiqueta(item) for item in tareas] or ["Seleccione tarea"])

        texto = filtro.lower().strip()
        self.tabla_trabajadores.delete(*self.tabla_trabajadores.get_children())
        indice = 0
        for trabajador in trabajadores:
            fila = (trabajador.get("codigo", ""), trabajador.get("nombre", ""))
            if not texto or texto in self._etiqueta(trabajador).lower():
                self.tabla_trabajadores.insert("", "end", iid=trabajador["id"], values=fila, tags=(self._tag_fila(indice),))
                indice += 1

        self.tabla_tareas.delete(*self.tabla_tareas.get_children())
        indice = 0
        for tarea in tareas:
            fila = (tarea.get("codigo", ""), tarea.get("nombre", ""))
            if not texto or texto in self._etiqueta(tarea).lower():
                self.tabla_tareas.insert("", "end", iid=tarea["id"], values=fila, tags=(self._tag_fila(indice),))
                indice += 1

        self.tabla_registros.delete(*self.tabla_registros.get_children())
        indice = 0
        for registro in datos["registros"]:
            trabajador = self._etiqueta_por_id(trabajadores, registro["trabajador_id"])
            tarea = self._etiqueta_por_id(tareas, registro["tarea_id"])
            fila = (trabajador, tarea, f'{float(registro["valor"]):.2f}', registro.get("criterio", "Costo"))
            if not texto or texto in " ".join(fila).lower():
                self.tabla_registros.insert("", "end", iid=registro["id"], values=fila, tags=(self._tag_fila(indice),))
                indice += 1

        resultado = datos.get("ultimo_resultado", {})
        self.info_criterio.configure(text=self._texto_criterio(self.criterio.get()))
        registrados, requeridos, faltantes = self._estado_matriz(trabajadores, tareas, datos["registros"])
        estado = "listo para calcular" if requeridos and not faltantes else f"faltan {len(faltantes)} combinaciones"
        self.progreso.configure(text=f"Valores capturados: {registrados} / {requeridos} - {estado}")
        resumen = resultado.get("resumen", "Aun no se ha calculado una asignacion.")
        interpretacion = resultado.get("interpretacion", "")
        self.resumen.configure(text=f"{resumen}\n{interpretacion}" if interpretacion else resumen)
        self.total.configure(text=f'{self._etiqueta_total(resultado)}: {float(resultado.get("costo_total", 0) or 0):.2f}')
        self.tabla_resultados.delete(*self.tabla_resultados.get_children())
        for indice, item in enumerate(resultado.get("asignaciones", [])):
            self.tabla_resultados.insert(
                "",
                "end",
                values=(item["trabajador"], item["tarea"], f'{item["valor"]:.2f}'),
                tags=(self._tag_fila(indice),),
            )

        self.tabla_historial.delete(*self.tabla_historial.get_children())
        for indice, item in enumerate(datos.get("historial_asignacion", [])[-5:]):
            self.tabla_historial.insert(
                "",
                "end",
                values=(item.get("fecha", ""), item.get("criterio", ""), f'{item.get("total", 0):.2f}'),
                tags=(self._tag_fila(indice),),
            )

    def guardar_trabajador(self) -> None:
        codigo = self.codigo_trabajador.get().strip().upper()
        nombre = self.nombre_trabajador.get().strip()
        if not codigo:
            messagebox.showwarning("Dato requerido", "Escriba el codigo del trabajador.")
            return
        if not nombre:
            messagebox.showwarning("Dato requerido", "Escriba el nombre del trabajador.")
            return
        if not self._codigo_valido(codigo, "T"):
            messagebox.showwarning("Codigo invalido", "El codigo del trabajador debe iniciar con T. Ejemplo: T001.")
            return
        datos = self.app.store.data["trabajadores"]
        if self._codigo_repetido(datos, codigo, self.trabajador_editando):
            messagebox.showwarning("Codigo repetido", "Ya existe un trabajador con ese codigo.")
            return
        if self.trabajador_editando:
            self._actualizar_item(datos, self.trabajador_editando, codigo, nombre)
            self.trabajador_editando = None
        else:
            datos.append({"id": self.app.store.nuevo_id(), "codigo": codigo, "nombre": nombre})
        self._limpiar_resultado_actual()
        self.codigo_trabajador.delete(0, "end")
        self.nombre_trabajador.delete(0, "end")
        self.app.guardar_y_refrescar()
        self.actualizar()

    def guardar_tarea(self) -> None:
        codigo = self.codigo_tarea.get().strip().upper()
        nombre = self.nombre_tarea.get().strip()
        if not codigo:
            messagebox.showwarning("Dato requerido", "Escriba el codigo de la tarea.")
            return
        if not nombre:
            messagebox.showwarning("Dato requerido", "Escriba el nombre de la tarea.")
            return
        if not self._codigo_valido(codigo, "A"):
            messagebox.showwarning("Codigo invalido", "El codigo de la tarea debe iniciar con A. Ejemplo: A001.")
            return
        datos = self.app.store.data["tareas"]
        if self._codigo_repetido(datos, codigo, self.tarea_editando):
            messagebox.showwarning("Codigo repetido", "Ya existe una tarea con ese codigo.")
            return
        if self.tarea_editando:
            self._actualizar_item(datos, self.tarea_editando, codigo, nombre)
            self.tarea_editando = None
        else:
            datos.append({"id": self.app.store.nuevo_id(), "codigo": codigo, "nombre": nombre})
        self._limpiar_resultado_actual()
        self.codigo_tarea.delete(0, "end")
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

        trabajador_id = self._id_por_etiqueta(self.app.store.data["trabajadores"], trabajador)
        tarea_id = self._id_por_etiqueta(self.app.store.data["tareas"], tarea)
        if not trabajador_id or not tarea_id:
            messagebox.showwarning("Seleccion requerida", "Seleccione un trabajador y una tarea.")
            return

        registros = self.app.store.data["registros"]
        existente = self.registro_editando or self._registro_existente(trabajador_id, tarea_id)
        duplicado = self._registro_existente(trabajador_id, tarea_id, ignorar_id=self.registro_editando)
        if duplicado:
            messagebox.showwarning("Registro duplicado", "Ya existe un valor para ese trabajador y esa tarea.")
            return
        criterio_actual = self.criterio.get()
        if criterio_actual == "Eficiencia" and valor > 100:
            messagebox.showwarning("Valor invalido", "La eficiencia debe estar entre 0 y 100.")
            return
        if self._mezcla_criterios(registros, criterio_actual, existente):
            messagebox.showwarning(
                "Criterio mezclado",
                "Ya existen valores con otro criterio. Elimine registros o use el mismo criterio para todos.",
            )
            return
        if existente:
            for registro in registros:
                if registro["id"] == existente:
                    registro.update({"trabajador_id": trabajador_id, "tarea_id": tarea_id, "valor": valor, "criterio": criterio_actual})
                    break
        else:
            registros.append(
                {
                    "id": self.app.store.nuevo_id(),
                    "trabajador_id": trabajador_id,
                    "tarea_id": tarea_id,
                    "valor": valor,
                    "criterio": criterio_actual,
                }
            )
        self._limpiar_resultado_actual()
        self.registro_editando = None
        self.valor.delete(0, "end")
        self.app.guardar_y_refrescar()
        self.actualizar()

    def calcular(self) -> None:
        datos = self.app.store.data
        if self._hay_criterios_mezclados(datos["registros"]):
            messagebox.showwarning("Criterios mezclados", "Todos los valores deben usar el mismo criterio.")
            return
        if self._mezcla_criterios(datos["registros"], self.criterio.get()):
            messagebox.showwarning(
                "Criterio distinto",
                "El criterio seleccionado no coincide con los valores capturados.",
            )
            return
        resultado = self.algoritmo.resolver(datos["trabajadores"], datos["tareas"], datos["registros"], self.criterio.get())
        datos["ultimo_resultado"] = {
            "asignaciones": resultado.asignaciones,
            "costo_total": resultado.costo_total,
            "resumen": resultado.resumen,
            "interpretacion": resultado.interpretacion,
        }
        if resultado.asignaciones:
            datos.setdefault("historial_asignacion", []).append(
                {
                    "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "criterio": self.criterio.get(),
                    "total": resultado.costo_total,
                }
            )
            datos["historial_asignacion"] = datos["historial_asignacion"][-5:]
        self.app.guardar_y_refrescar()
        self.actualizar()
        mensaje = f"{resultado.resumen}\n\n{resultado.interpretacion}" if resultado.interpretacion else resultado.resumen
        messagebox.showinfo("Asignacion calculada", mensaje)

    def cargar_ejemplo(self) -> None:
        if not messagebox.askyesno("Cargar ejemplo", "Desea reemplazar la asignacion actual con datos de ejemplo?"):
            return

        trabajadores_base = [
            ("T001", "Ana Martinez"),
            ("T002", "Isaias Cañas"),
            ("T003", "Norma Vasquez"),
            ("T004", "Sofia Ramirez"),
        ]
        tareas_base = [
            ("A001", "Diseño Interfaz"),
            ("A002", "Programacion"),
            ("A003", "Prueba"),
            ("A004", "Bases de Datos"),
        ]
        matriz_costos = [
            [80, 120, 90, 110],
            [95, 75, 100, 85],
            [70, 105, 80, 95],
            [100, 90, 65, 120],
        ]

        trabajadores = [
            {"id": self.app.store.nuevo_id(), "codigo": codigo, "nombre": nombre}
            for codigo, nombre in trabajadores_base
        ]
        tareas = [
            {"id": self.app.store.nuevo_id(), "codigo": codigo, "nombre": nombre}
            for codigo, nombre in tareas_base
        ]
        registros = []
        for trabajador_indice, trabajador in enumerate(trabajadores):
            for tarea_indice, tarea in enumerate(tareas):
                registros.append(
                    {
                        "id": self.app.store.nuevo_id(),
                        "trabajador_id": trabajador["id"],
                        "tarea_id": tarea["id"],
                        "valor": matriz_costos[trabajador_indice][tarea_indice],
                        "criterio": "Costo",
                    }
                )

        resultado = self.algoritmo.resolver(trabajadores, tareas, registros, "Costo")
        datos = self.app.store.data
        datos["trabajadores"] = trabajadores
        datos["tareas"] = tareas
        datos["registros"] = registros
        datos["ultimo_resultado"] = {
            "asignaciones": resultado.asignaciones,
            "costo_total": resultado.costo_total,
            "resumen": resultado.resumen,
            "interpretacion": resultado.interpretacion,
        }
        datos["historial_asignacion"] = [
            {
                "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "criterio": "Costo",
                "total": resultado.costo_total,
            }
        ]
        self.criterio.set("Costo")
        self.limpiar_personas()
        self.valor.delete(0, "end")
        self.app.guardar_y_refrescar()
        self.actualizar()
        messagebox.showinfo("Ejemplo cargado", "Se cargaron 4 trabajadores, 4 tareas y 16 valores de costo.")

    def limpiar_asignacion(self) -> None:
        if not messagebox.askyesno("Limpiar asignacion", "Desea borrar trabajadores, tareas, valores y resultado?"):
            return
        datos = self.app.store.data
        datos["trabajadores"] = []
        datos["tareas"] = []
        datos["registros"] = []
        datos["ultimo_resultado"] = {}
        datos["historial_asignacion"] = []
        self.registro_editando = None
        self.limpiar_personas()
        self.valor.delete(0, "end")
        self.app.guardar_y_refrescar()
        self.actualizar()

    def seleccionar_registro(self, _event=None) -> None:
        seleccion = self.tabla_registros.selection()
        self.registro_editando = seleccion[0] if seleccion else None

    def seleccionar_trabajador(self, _event=None) -> None:
        seleccion = self.tabla_trabajadores.selection()
        self.trabajador_seleccionado = seleccion[0] if seleccion else None
        if not self.trabajador_seleccionado:
            return
        trabajador = self._item_por_id(self.app.store.data["trabajadores"], self.trabajador_seleccionado)
        if not trabajador:
            return
        self.trabajador_editando = trabajador["id"]
        self.codigo_trabajador.delete(0, "end")
        self.codigo_trabajador.insert(0, trabajador.get("codigo", ""))
        self.nombre_trabajador.delete(0, "end")
        self.nombre_trabajador.insert(0, trabajador.get("nombre", ""))

    def seleccionar_tarea(self, _event=None) -> None:
        seleccion = self.tabla_tareas.selection()
        self.tarea_seleccionada = seleccion[0] if seleccion else None
        if not self.tarea_seleccionada:
            return
        tarea = self._item_por_id(self.app.store.data["tareas"], self.tarea_seleccionada)
        if not tarea:
            return
        self.tarea_editando = tarea["id"]
        self.codigo_tarea.delete(0, "end")
        self.codigo_tarea.insert(0, tarea.get("codigo", ""))
        self.nombre_tarea.delete(0, "end")
        self.nombre_tarea.insert(0, tarea.get("nombre", ""))

    def cargar_registro(self) -> None:
        if not self.registro_editando:
            messagebox.showinfo("Seleccione un registro", "Elija un registro de la tabla.")
            return
        registro = next((item for item in self.app.store.data["registros"] if item["id"] == self.registro_editando), None)
        if not registro:
            return
        self.combo_trabajador.set(self._etiqueta_por_id(self.app.store.data["trabajadores"], registro["trabajador_id"]))
        self.combo_tarea.set(self._etiqueta_por_id(self.app.store.data["tareas"], registro["tarea_id"]))
        self.valor.delete(0, "end")
        self.valor.insert(0, str(registro["valor"]))
        self.criterio.set(registro.get("criterio", "Costo"))

    def eliminar_registro(self) -> None:
        if not self.registro_editando:
            messagebox.showinfo("Seleccione un registro", "Elija un registro de la tabla.")
            return
        if not messagebox.askyesno("Confirmar eliminacion", "Desea eliminar el registro seleccionado?"):
            return
        self.app.store.data["registros"] = [item for item in self.app.store.data["registros"] if item["id"] != self.registro_editando]
        self.registro_editando = None
        self.app.store.data["ultimo_resultado"] = {}
        self.app.store.data["historial_asignacion"] = []
        self.app.guardar_y_refrescar()
        self.actualizar()

    def eliminar_registros(self) -> None:
        if not self.app.store.data["registros"]:
            messagebox.showinfo("Sin registros", "No hay registros capturados para eliminar.")
            return
        if not messagebox.askyesno(
            "Confirmar eliminacion",
            "Desea eliminar todos los valores capturados sin borrar trabajadores ni tareas?",
        ):
            return
        self.app.store.data["registros"] = []
        self.app.store.data["ultimo_resultado"] = {}
        self.app.store.data["historial_asignacion"] = []
        self.registro_editando = None
        self.valor.delete(0, "end")
        self.app.guardar_y_refrescar()
        self.actualizar()

    def eliminar_trabajador(self) -> None:
        if not self.trabajador_seleccionado:
            messagebox.showinfo("Seleccione un trabajador", "Elija un trabajador de la lista.")
            return
        if not messagebox.askyesno(
            "Confirmar eliminacion",
            "Desea eliminar este trabajador y sus valores registrados?",
        ):
            return
        datos = self.app.store.data
        datos["trabajadores"] = [item for item in datos["trabajadores"] if item["id"] != self.trabajador_seleccionado]
        datos["registros"] = [
            item for item in datos["registros"] if item["trabajador_id"] != self.trabajador_seleccionado
        ]
        datos["ultimo_resultado"] = {}
        datos["historial_asignacion"] = []
        self.trabajador_seleccionado = None
        self.limpiar_personas()
        self.app.guardar_y_refrescar()
        self.actualizar()

    def eliminar_tarea(self) -> None:
        if not self.tarea_seleccionada:
            messagebox.showinfo("Seleccione una tarea", "Elija una tarea de la lista.")
            return
        if not messagebox.askyesno("Confirmar eliminacion", "Desea eliminar esta tarea y sus valores registrados?"):
            return
        datos = self.app.store.data
        datos["tareas"] = [item for item in datos["tareas"] if item["id"] != self.tarea_seleccionada]
        datos["registros"] = [item for item in datos["registros"] if item["tarea_id"] != self.tarea_seleccionada]
        datos["ultimo_resultado"] = {}
        datos["historial_asignacion"] = []
        self.tarea_seleccionada = None
        self.limpiar_personas()
        self.app.guardar_y_refrescar()
        self.actualizar()

    def limpiar_personas(self) -> None:
        self.codigo_trabajador.delete(0, "end")
        self.nombre_trabajador.delete(0, "end")
        self.codigo_tarea.delete(0, "end")
        self.nombre_tarea.delete(0, "end")
        self.trabajador_editando = None
        self.tarea_editando = None
        self.trabajador_seleccionado = None
        self.tarea_seleccionada = None

    def ver_faltantes(self) -> None:
        datos = self.app.store.data
        _registrados, _requeridos, faltantes = self._estado_matriz(
            datos["trabajadores"], datos["tareas"], datos["registros"]
        )
        if not datos["trabajadores"] or not datos["tareas"]:
            messagebox.showinfo("Datos incompletos", "Registre trabajadores y tareas para formar la matriz.")
            return
        if not faltantes:
            messagebox.showinfo("Matriz completa", "No faltan valores. La asignacion ya puede calcularse.")
            return
        messagebox.showinfo("Combinaciones faltantes", "\n".join(faltantes[:20]))

    def _registro_existente(self, trabajador_id: str, tarea_id: str, ignorar_id: str | None = None) -> str | None:
        for registro in self.app.store.data["registros"]:
            if (
                registro["trabajador_id"] == trabajador_id
                and registro["tarea_id"] == tarea_id
                and registro["id"] != ignorar_id
            ):
                return registro["id"]
        return None

    def _limpiar_resultado_actual(self) -> None:
        self.app.store.data["ultimo_resultado"] = {}
        self.app.store.data["historial_asignacion"] = []

    def _estado_matriz(
        self,
        trabajadores: list[dict],
        tareas: list[dict],
        registros: list[dict],
    ) -> tuple[int, int, list[str]]:
        valores = {(registro["trabajador_id"], registro["tarea_id"]) for registro in registros}
        requeridos = len(trabajadores) * len(tareas)
        faltantes = []
        for trabajador in trabajadores:
            for tarea in tareas:
                if (trabajador["id"], tarea["id"]) not in valores:
                    faltantes.append(f"{self._etiqueta(trabajador)} / {self._etiqueta(tarea)}")
        return len(valores), requeridos, faltantes

    def _texto_criterio(self, criterio: str) -> str:
        textos = {
            "Costo": "Costo: se busca la combinacion con menor costo total.",
            "Tiempo": "Tiempo: se busca la combinacion con menor duracion total.",
            "Eficiencia": "Eficiencia: se busca la combinacion con mayor desempeno total.",
        }
        return textos.get(criterio, "")

    def _etiqueta_total(self, resultado: dict) -> str:
        asignaciones = resultado.get("asignaciones", [])
        criterio = asignaciones[0].get("criterio", self.criterio.get()) if asignaciones else self.criterio.get()
        if criterio == "Eficiencia":
            return "Eficiencia total"
        if criterio == "Tiempo":
            return "Tiempo total"
        return "Costo total"

    def _mezcla_criterios(self, registros: list[dict], criterio: str, registro_editando: str | None = None) -> bool:
        for registro in registros:
            if registro["id"] != registro_editando and registro.get("criterio", "Costo") != criterio:
                return True
        return False

    def _hay_criterios_mezclados(self, registros: list[dict]) -> bool:
        criterios = {registro.get("criterio", "Costo") for registro in registros}
        return len(criterios) > 1

    def _etiqueta(self, item: dict) -> str:
        codigo = item.get("codigo", "").strip()
        nombre = item.get("nombre", "").strip()
        return f"{codigo} - {nombre}" if codigo else nombre

    def _etiqueta_por_id(self, coleccion: list[dict], item_id: str) -> str:
        return next((self._etiqueta(item) for item in coleccion if item["id"] == item_id), "Sin registro")

    def _id_por_etiqueta(self, coleccion: list[dict], etiqueta: str) -> str | None:
        return next((item["id"] for item in coleccion if self._etiqueta(item) == etiqueta), None)

    def _codigo_repetido(self, coleccion: list[dict], codigo: str, item_editando: str | None = None) -> bool:
        return any(item.get("codigo", "").upper() == codigo and item["id"] != item_editando for item in coleccion)

    def _codigo_valido(self, codigo: str, prefijo: str) -> bool:
        return codigo.startswith(prefijo) and codigo[1:].isdigit()

    def _item_por_id(self, coleccion: list[dict], item_id: str) -> dict | None:
        return next((item for item in coleccion if item["id"] == item_id), None)

    def _actualizar_item(self, coleccion: list[dict], item_id: str, codigo: str, nombre: str) -> None:
        for item in coleccion:
            if item["id"] == item_id:
                item["codigo"] = codigo
                item["nombre"] = nombre
                break
