import subprocess
import sys
import os
import venv

# Nombre del entorno virtual
venv_dir = "venv"

# Paso 1: Crear el entorno virtual si no existe
if not os.path.exists(venv_dir):
    print(f"Creando entorno virtual en ./{venv_dir}...")
    venv.create(venv_dir, with_pip=True)
else:
    print(f"El entorno virtual '{venv_dir}' ya existe.")

# Ruta al ejecutable de pip dentro del entorno virtual
pip_executable = os.path.join(venv_dir, "Scripts", "pip.exe") if os.name == "nt" else os.path.join(venv_dir, "bin", "pip")

# Paso 2: Instalar paquetes desde requirements 5.txt
requirements_file = "requirements.txt"
if os.path.exists(requirements_file):
    print(f"Instalando dependencias desde '{requirements_file}'...")
    subprocess.check_call([pip_executable, "install", "-r", requirements_file])
else:
    print(f"Archivo '{requirements_file}' no encontrado.")
    sys.exit(1)

# Paso 3: Ejecutar download_models.py usando el entorno virtual
download_script = "download_models.py"
python_executable = os.path.join(venv_dir, "Scripts", "python.exe") if os.name == "nt" else os.path.join(venv_dir, "bin", "python")

if os.path.exists(download_script):
    print(f"Ejecutando '{download_script}' para descargar modelos...")
    subprocess.check_call([python_executable, download_script])
else:
    print(f"Archivo '{download_script}' no encontrado.")
    sys.exit(1)

print("Instalación completada correctamente.")
