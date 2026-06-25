# Sistema de Asignacion de Tareas y Proyectos

Aplicacion de escritorio desarrollada en Python para una asignatura de Metodos de Optimizacion. Permite registrar trabajadores, tareas, valores de costo/tiempo/eficiencia, resolver automaticamente la mejor asignacion, planificar actividades con dependencias y exportar reportes profesionales en PDF y Excel.

## Tecnologias

- Python 3
- CustomTkinter
- Pandas
- OpenPyXL
- ReportLab
- Matplotlib
- Tkcalendar
- JSON para persistencia local

## Caso empresarial simulado

El archivo `datos/datos.json` incluye un caso base de la empresa **Muebles del Pacifico S.A.**. El escenario consiste en planificar la produccion e instalacion de mobiliario para una nueva sala de exhibicion. El sistema ya trae trabajadores, tareas, costos y actividades con precedencias para demostrar la asignacion automatizada, el cronograma, el PDF y el Excel.

## Instalacion

Desde la carpeta del proyecto:

```bash
cd "Sistema de Planificación y Asignación"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Si no usa entorno virtual:

```bash
cd "Sistema de Planificación y Asignación"
pip install -r requirements.txt
python main.py
```

Tambien puede abrir la aplicacion con doble clic en `iniciar.bat`.

Si Windows muestra `python no se reconoce`, instale Python 3 desde python.org y active la opcion **Add python.exe to PATH** durante la instalacion.

Si aparece un error como `ModuleNotFoundError: No module named 'matplotlib'`, ejecute primero:

```bash
python -m pip install -r requirements.txt
```

O abra `instalar_dependencias.bat` con doble clic.

## Estructura

```text
Sistema de Planificación y Asignación/
  main.py
  requirements.txt
  README.md
  interfaz/
    menu_principal.py
    modulo_asignacion.py
    modulo_gantt.py
  logica/
    algoritmo_asignacion.py
    generador_gantt.py
    generador_pdf.py
    generador_excel.py
  datos/
    datos.json
  reportes/
  recursos/
```

## Uso general

1. Abra el dashboard para ver indicadores generales.
2. Entre al modulo Asignacion.
3. Registre trabajadores y tareas.
4. Registre un valor para cada combinacion trabajador-tarea.
5. Elija el criterio: Costo, Tiempo o Eficiencia.
6. Presione Calcular mejor asignacion.
7. Entre al modulo Gantt para registrar actividades, fechas, duracion y dependencias.
8. Exporte PDF o Excel desde el menu lateral.

La aplicacion no muestra matrices ni calculos tecnicos al usuario. Toda la optimizacion se ejecuta internamente.
