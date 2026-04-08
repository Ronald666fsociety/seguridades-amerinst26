import os
import subprocess
import customtkinter

# Find customtkinter path
ctk_path = os.path.dirname(customtkinter.__file__)

# Define build command
# --noconsole: No terminal window
# --onefile: Single .exe
# --add-data: Include CTA theme/assets folder
# --name: Specific name for the .exe
# In Windows, the separator for --add-data is ';'

command = [
    "pyinstaller",
    "--noconsole",
    "--onefile",
    f"--add-data={ctk_path};customtkinter",
    "--name=AsistenciaAmerinst",
    "main.py"
]

print(f"Iniciando empaquetado... esto puede tardar unos minutos.")
print(f"Ruta de CustomTkinter: {ctk_path}")

try:
    subprocess.run(command, check=True)
    print("\n¡ÉXITO! El ejecutable se encuentra en la carpeta 'dist/'.")
except subprocess.CalledProcessError as e:
    print(f"\nERROR durante el empaquetado: {e}")
except Exception as e:
    print(f"\nOcurrió un error inesperado: {e}")
