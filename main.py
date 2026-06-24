from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

try:
    from interfaz.menu_principal import SistemaOptimizacionApp
except ModuleNotFoundError as error:
    paquete = error.name or "una dependencia"
    print(f"Falta instalar el paquete: {paquete}")
    print("Ejecute este comando desde la carpeta del proyecto:")
    print("python -m pip install -r requirements.txt")
    print("Tambien puede abrir instalar_dependencias.bat con doble clic.")
    raise SystemExit(1) from error


if __name__ == "__main__":
    app = SistemaOptimizacionApp()
    app.mainloop()
