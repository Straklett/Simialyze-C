from sentence_transformers import SentenceTransformer
import os

# Lista de modelos a descargar
model_names = [
    "all-mpnet-base-v2",
    "distiluse-base-multilingual-cased-v2",
    "LaBSE"
]

# Carpeta donde se guardarán los modelos
output_dir = "models"

# Crear la carpeta si no existe
os.makedirs(output_dir, exist_ok=True)

# Descargar y guardar cada modelo
for model_name in model_names:
    print(f"Descargando modelo: {model_name}")
    model = SentenceTransformer(model_name)
    model_path = os.path.join(output_dir, model_name)
    model.save(model_path)
    print(f"Modelo guardado en: {model_path}")
