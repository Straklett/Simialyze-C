import sys
import os

def resource_path(relative_path):
    """Devuelve la ruta absoluta al recurso, compatible con PyInstaller y Nuitka."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    elif '__compiled__' in globals():
        return os.path.join(os.path.dirname(sys.executable), relative_path)
    else:
        return os.path.abspath(relative_path)

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QTabWidget, QFileDialog,
    QComboBox, QLineEdit, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QCheckBox
import pandas as pd
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import normalize
from sklearn.cluster import DBSCAN
import matplotlib.pyplot as plt
import seaborn as sns

def sanitize_filename_component(text):
    return str(text).replace('.', '_').replace(' ', '_')

class SemanticAnalysisApp(QWidget):
    def __init__(self):
        super().__init__()
        self.filePath = None
        self.exportDir = None
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Simialyze C - Confirmatory Semantic Analysis and Clustering')
        self.setGeometry(100, 100, 800, 600)

        layout = QVBoxLayout()

        self.loadFileButton = QPushButton('Cargar archivo .xlsx')
        self.loadFileButton.clicked.connect(self.loadFile)
        layout.addWidget(self.loadFileButton)

        self.tabs = QTabWidget()
        self.csaTab = QWidget()
        self.esaTab = QWidget()
        self.clusteringTab = QWidget()
        self.tabs.addTab(self.csaTab, 'Confirmatory Semantic Analysis (CSA)')
        self.tabs.addTab(self.clusteringTab, 'Clustering Test')
        layout.addWidget(self.tabs)

        # CSA Tab layout
        csaLayout = QVBoxLayout()
        self.modelComboBox = QComboBox()
        self.modelComboBox.addItems(['SBERT (all-mpnet)', 'SBERT (Distiluse Multilingual)', 'LaBSE'])
        csaLayout.addWidget(QLabel('Seleccionar modelo:'))
        csaLayout.addWidget(self.modelComboBox)

        self.normalizeCSACheckBox = QCheckBox("Aplicar normalización")
        csaLayout.addWidget(self.normalizeCSACheckBox)

        self.subgroupsLineEdit = QLineEdit()
        csaLayout.addWidget(QLabel('Definir subgrupos (ej. 1-5,6-10,11-15):'))
        csaLayout.addWidget(QLabel('Nota: El primer ítem de la lista corresponde a 1, luego especifica los rangos como en el ejemplo.'))
        csaLayout.addWidget(self.subgroupsLineEdit)

        self.clusteringMethodComboBox = QComboBox()
        self.clusteringMethodComboBox.addItems(['Jerárquico', 'DBSCAN'])
        self.clusteringMethodComboBox.currentTextChanged.connect(self.updateCSAClusteringParams)
        csaLayout.addWidget(QLabel('Método de clustering:'))
        csaLayout.addWidget(self.clusteringMethodComboBox)

        csaLayout.addWidget(QLabel("Distancia de corte (jerárquico):"))
        self.thresholdLineEdit = QLineEdit("1.3")
        csaLayout.addWidget(self.thresholdLineEdit)

        csaLayout.addWidget(QLabel("eps (DBSCAN):"))
        self.epsLineEdit = QLineEdit("0.8")
        csaLayout.addWidget(self.epsLineEdit)

        csaLayout.addWidget(QLabel("min_samples (DBSCAN):"))
        self.minSamplesLineEdit = QLineEdit("2")
        csaLayout.addWidget(self.minSamplesLineEdit)

        self.runAnalysisButton = QPushButton('Ejecutar análisis')
        self.runAnalysisButton.clicked.connect(self.runAnalysis)
        layout.addWidget(self.runAnalysisButton)

        self.exportDirButton = QPushButton('Seleccionar directorio de exportación')
        self.exportDirButton.clicked.connect(self.selectExportDir)
        layout.addWidget(self.exportDirButton)

        self.csaTab.setLayout(csaLayout)
   

        # Clustering Test Tab layout
        clusteringLayout = QVBoxLayout()

        self.clusteringMethodTestComboBox = QComboBox()
        self.clusteringModelTestComboBox = QComboBox()
        self.clusteringModelTestComboBox.addItems(['SBERT (all-mpnet)', 'SBERT (Distiluse Multilingual)', 'LaBSE'])
        clusteringLayout.addWidget(QLabel('Seleccionar modelo:'))
        clusteringLayout.addWidget(self.clusteringModelTestComboBox)

        self.normalizeTestCheckBox = QCheckBox("Aplicar normalización")
        clusteringLayout.addWidget(self.normalizeTestCheckBox)

        self.clusteringMethodTestComboBox.addItems(['Jerárquico', 'DBSCAN'])
        self.clusteringMethodTestComboBox.currentTextChanged.connect(self.updateClusteringTestParams)
        clusteringLayout.addWidget(QLabel('Método de clustering:'))
        clusteringLayout.addWidget(self.clusteringMethodTestComboBox)

        clusteringLayout.addWidget(QLabel("Rango de distancia (jerárquico) - min,max,paso:"))
        self.thresholdRangeLineEdit = QLineEdit("0.1,2.1,0.1")
        clusteringLayout.addWidget(self.thresholdRangeLineEdit)

        clusteringLayout.addWidget(QLabel("Rango de eps (DBSCAN) - min,max,paso:"))
        self.epsRangeLineEdit = QLineEdit("0.1,2.1,0.1")
        clusteringLayout.addWidget(self.epsRangeLineEdit)

        clusteringLayout.addWidget(QLabel("min_samples (DBSCAN):"))
        self.minSamplesTestLineEdit = QLineEdit("2")
        clusteringLayout.addWidget(self.minSamplesTestLineEdit)

        self.updateClusteringTestParams()

        self.runClusteringTestButton = QPushButton('Ejecutar Clustering Test')
        self.runClusteringTestButton.clicked.connect(self.runClusteringTest)
        clusteringLayout.addWidget(self.runClusteringTestButton)

        self.clusteringTab.setLayout(clusteringLayout)

        self.statusLabel = QLabel("Simialyze C v1.1.0")
        layout.addWidget(self.statusLabel)

        self.setLayout(layout)
        

    def updateCSAClusteringParams(self):
        method = self.clusteringMethodComboBox.currentText()
        self.thresholdLineEdit.setVisible(method == 'Jerárquico')
        self.epsLineEdit.setVisible(method == 'DBSCAN')
        self.minSamplesLineEdit.setVisible(method == 'DBSCAN')

    def loadFile(self):
        fileName, _ = QFileDialog.getOpenFileName(self, "Cargar archivo .xlsx", "", "Excel Files (*.xlsx)")
        if fileName:
            self.filePath = fileName
            QMessageBox.information(self, "Archivo cargado", f"Archivo cargado: {fileName}")

    def selectExportDir(self):
        directory = QFileDialog.getExistingDirectory(self, "Seleccionar directorio de exportación")
        if directory:
            self.exportDir = directory
            QMessageBox.information(self, "Directorio seleccionado", f"Directorio seleccionado: {directory}")

    def runAnalysis(self):
        if not self.filePath or not self.exportDir:
            QMessageBox.warning(self, "Faltan datos", "Debes cargar un archivo y seleccionar un directorio de exportación.")
            return

        activeTab = self.tabs.currentIndex()
        if activeTab == 0:
            self.runCSAAnalysis()
        elif activeTab == 1:
            self.runClusteringTest()

    def parseSubgroups(self, subgroupsText, max_index):
        subgroups = {}
        ranges = subgroupsText.split(',')
        for i, r in enumerate(ranges):
            try:
                start, end = map(int, r.strip().split('-'))
                start -= 1
                end -= 1
                if start > end:
                    raise ValueError(f"El rango '{r}' está mal especificado (inicio > fin).")
                if start < 0 or end >= max_index:
                    raise IndexError(f"El rango '{r}' excede los límites del archivo (1 a {max_index}).")
                subgroups[f'Grupo {i+1}'] = list(range(start, end + 1))
            except ValueError:
                raise ValueError(f"Rango inválido: '{r}'. Usa el formato 'inicio-fin' con números enteros.")
            except IndexError as e:
                raise IndexError(str(e))
        return subgroups

    def runCSAAnalysis(self):
        modelType = self.modelComboBox.currentText()
        df = pd.read_excel(self.filePath, engine='openpyxl')
        if 'Item' not in df.columns:
            QMessageBox.critical(self, "Error de archivo", "El archivo debe tener una columna llamada 'Item'.")
            return

        df = pd.read_excel(self.filePath, engine='openpyxl')
        if 'Item' not in df.columns:
            QMessageBox.critical(self, "Error de archivo", "El archivo debe tener una columna llamada 'Item'.")
            return

        try:
            subgroups = self.parseSubgroups(self.subgroupsLineEdit.text(), len(df))
        except Exception as e:
            QMessageBox.critical(self, "Error en subgrupos", str(e))
            return

        if 'Item' not in df.columns:
            QMessageBox.critical(self, "Error de archivo", "El archivo debe tener una columna llamada 'Item'.")
            return

        if modelType == 'LaBSE':
            self.runLaBSEAnalysis(df, subgroups)
        elif modelType == 'SBERT (Distiluse Multilingual)':
            self.runSBERTDAnalysis(df, subgroups)
        elif modelType == 'SBERT (all-mpnet)':
            self.runSBERTAnalysis(df, subgroups)

    def runLaBSEAnalysis(self, df, subgroups):
        model = SentenceTransformer(resource_path('models/LaBSE'))
        embeddings = model.encode(df["Item"].tolist())
        normalized = self.normalizeCSACheckBox.isChecked()
        if normalized:
            embeddings = normalize(embeddings)
        self.calculateMetrics(df, embeddings, subgroups, 'LaBSE', normalization_applied=normalized)

    def runSBERTDAnalysis(self, df, subgroups):
        model = SentenceTransformer(resource_path("models/distiluse-base-multilingual-cased-v2"))
        embeddings = model.encode(df["Item"].tolist())
        normalized = self.normalizeCSACheckBox.isChecked()
        if normalized:
            embeddings = normalize(embeddings)
        self.calculateMetrics(df, embeddings, subgroups, 'SBERT (Distiluse Multilingual)', normalization_applied=normalized)

    def runSBERTAnalysis(self, df, subgroups):
        model = SentenceTransformer(resource_path("models/all-mpnet-base-v2"))
        embeddings = model.encode(df["Item"].tolist())
        normalized = self.normalizeCSACheckBox.isChecked()
        if normalized:
            embeddings = normalize(embeddings)
        self.calculateMetrics(df, embeddings, subgroups, 'SBERT (all-mpnet)', normalization_applied=normalized)

    def calculateMetrics(self, df, embeddings, subgroups, modelType, normalization_applied=False):
        similarity_matrix = cosine_similarity(embeddings)
        results = []

        method = self.clusteringMethodComboBox.currentText()
        threshold = None
        eps = None
        min_samples = None

        for group_name, indices in subgroups.items():
            if len(indices) < 2:
                for idx in indices:
                    results.append({
                        'Item': df['Item'][idx],
                        'Subgrupo': group_name,
                        'Cluster': 'Sin clustering',
                        'Similitud Promedio Subgrupo': np.nan,
                        'Similitud Promedio sin Ítem': np.nan,
                        'Centralidad Semántica': np.nan,
                        'Varianza Similitud Subgrupo': np.nan,
                        'Desviación Estándar Subgrupo': np.nan,
                        'Silhouette Score Subgrupo': np.nan,
                        'Similitud Mínima': np.nan,
                        'Similitud Máxima': np.nan,
                        'Tamaño Subgrupo': len(indices),
                        'Densidad Semántica': np.nan,
                        'Normalización Aplicada': normalization_applied
                    })
                continue

            group_similarities = [
                similarity_matrix[i, j]
                for idx1, i in enumerate(indices)
                for j in indices[idx1 + 1:]
            ]

            avg_sim = np.mean(group_similarities) if group_similarities else 0
            var_sim = np.var(group_similarities) if group_similarities else 0
            std_sim = np.std(group_similarities) if group_similarities else 0
            min_sim = np.min(group_similarities) if group_similarities else 0
            max_sim = np.max(group_similarities) if group_similarities else 0
            group_size = len(indices)
            density = avg_sim / (group_size * (group_size - 1) / 2) if group_size > 1 else 0

            sub_embeddings = [embeddings[i] for i in indices]
            if method == 'Jerárquico':
                threshold = float(self.thresholdLineEdit.text())
                linked = linkage(sub_embeddings, method='ward')
                clusters = fcluster(linked, threshold, criterion='distance')
            elif method == 'DBSCAN':
                eps = float(self.epsLineEdit.text())
                min_samples = int(self.minSamplesLineEdit.text())
                db = DBSCAN(eps=eps, min_samples=min_samples, metric='euclidean')
                clusters = db.fit_predict(sub_embeddings)
                clusters = [c + 1 if c != -1 else 0 for c in clusters]

            labels = clusters
            label_counts = pd.Series(labels).value_counts()
            if len(set(labels)) > 1 and all(label_counts >= 2):
                silhouette_avg = silhouette_score(sub_embeddings, labels)
            else:
                silhouette_avg = np.nan

            for idx, cluster in zip(indices, clusters):
                reduced_indices = [i for i in indices if i != idx]
                reduced_similarities = [
                    similarity_matrix[i, j]
                    for idx1, i in enumerate(reduced_indices)
                    for j in reduced_indices[idx1 + 1:]
                ]
                avg_sim_reduced = np.mean(reduced_similarities) if reduced_similarities else 0
                centrality = np.mean([similarity_matrix[idx, i] for i in indices if i != idx])

                results.append({
                    'Item': df['Item'][idx],
                    'Subgrupo': group_name,
                    'Cluster': cluster,
                    'Similitud Promedio Subgrupo': avg_sim,
                    'Similitud Promedio sin Ítem': avg_sim_reduced,
                    'Centralidad Semántica': centrality,
                    'Varianza Similitud Subgrupo': var_sim,
                    'Desviación Estándar Subgrupo': std_sim,
                    'Silhouette Score Subgrupo': silhouette_avg,
                    'Similitud Mínima': min_sim,
                    'Similitud Máxima': max_sim,
                    'Tamaño Subgrupo': group_size,
                    'Densidad Semántica': density,
                    'Normalización Aplicada': normalization_applied
                })

        # Guardado único al final
        results_df = pd.DataFrame(results)

        suffix_parts = [method]

        if method == 'Jerárquico':
            suffix_parts.append(f"th{sanitize_filename_component(threshold)}")
        elif method == 'DBSCAN':
            suffix_parts.append(f"eps{sanitize_filename_component(eps)}")
            suffix_parts.append(f"min{min_samples}")

        suffix_parts.append("norm" if normalization_applied else "nonorm")
        suffix = "_" + "_".join(suffix_parts)

        base_filename = Path(self.exportDir) / f"CSA_results_{modelType}{suffix}"
        extension = ".xlsx"
        filename = base_filename.with_suffix(extension)
        counter = 1
        while filename.exists():
            filename = base_filename.with_name(f"{base_filename.stem}-{counter}").with_suffix(extension)
            counter += 1

        results_df.to_excel(filename, index=False)
        QMessageBox.information(self, "Análisis completado", f"Resultados guardados en '{filename}'")

    def updateClusteringTestParams(self):
        method = self.clusteringMethodTestComboBox.currentText()
        self.thresholdRangeLineEdit.setVisible(method == 'Jerárquico')
        self.epsRangeLineEdit.setVisible(method == 'DBSCAN')
        self.minSamplesTestLineEdit.setVisible(method == 'DBSCAN')

    def runClusteringTest(self):
        if not self.filePath or not self.exportDir:
            QMessageBox.warning(self, "Faltan datos", "Debes cargar un archivo y seleccionar un directorio de exportación.")
            return

        df = pd.read_excel(self.filePath, engine='openpyxl')
        if 'Item' not in df.columns:
            QMessageBox.critical(self, "Error de archivo", "El archivo debe tener una columna llamada 'Item'.")
            return

        modelType = self.clusteringModelTestComboBox.currentText()
        if modelType == 'LaBSE':
            model = SentenceTransformer(resource_path('models/LaBSE'))
            embeddings = model.encode(df["Item"].tolist())
            if self.normalizeTestCheckBox.isChecked():
                embeddings = normalize(embeddings)
        elif modelType == 'SBERT (Distiluse Multilingual)':
            model = SentenceTransformer(resource_path("models/distiluse-base-multilingual-cased-v2"))
            embeddings = model.encode(df["Item"].tolist())
            if self.normalizeTestCheckBox.isChecked():
                embeddings = normalize(embeddings)
        elif modelType == 'SBERT (all-mpnet)':
            model = SentenceTransformer(resource_path("models/all-mpnet-base-v2"))
            embeddings = model.encode(df["Item"].tolist())
            if self.normalizeTestCheckBox.isChecked():
                embeddings = normalize(embeddings)
        else:
            QMessageBox.critical(self, "Error de modelo", f"Modelo no reconocido: {modelType}")
            return

        method = self.clusteringMethodTestComboBox.currentText()
        num_clusters = []

        if method == 'Jerárquico':
            min_val, max_val, step = map(float, self.thresholdRangeLineEdit.text().split(','))
            thresholds = np.arange(min_val, max_val, step)
            for threshold in thresholds:
                linked = linkage(embeddings, method='ward')
                clusters = fcluster(linked, threshold, criterion='distance')
                num_clusters.append(len(set(clusters)))
            x_values = thresholds
            x_label = 'Distancia de corte'
        elif method == 'DBSCAN':
            min_val, max_val, step = map(float, self.epsRangeLineEdit.text().split(','))
            eps_values = np.arange(min_val, max_val, step)
            min_samples = int(self.minSamplesTestLineEdit.text())
            for eps in eps_values:
                db = DBSCAN(eps=eps, min_samples=min_samples, metric='euclidean')
                clusters = db.fit_predict(embeddings)
                clusters = [c + 1 if c != -1 else 0 for c in clusters]
                num_clusters.append(len(set(clusters)))
            x_values = eps_values
            x_label = 'eps'

        normalized = self.normalizeTestCheckBox.isChecked()

        # Crear DataFrame con resultados
        test_results_df = pd.DataFrame({
            x_label: x_values,
            'Número de clusters': num_clusters
        })

    # Graficar
        plt.figure(figsize=(10, 6))
        sns.lineplot(x=x_values, y=num_clusters, marker='o')
        plt.xlabel(x_label)
        plt.ylabel('Número de clusters')
        plt.title(f"Número de clusters en función de {x_label} ({'con' if normalized else 'sin'} normalización)")
        plt.grid(True)

        # Guardar imagen
        suffix_parts = [modelType, method]
        if method == 'Jerárquico':
            suffix_parts.append(f"range{sanitize_filename_component(self.thresholdRangeLineEdit.text())}")
        elif method == 'DBSCAN':
            suffix_parts.append(f"epsrange{sanitize_filename_component(self.epsRangeLineEdit.text())}")
            suffix_parts.append(f"min{self.minSamplesTestLineEdit.text()}")
        suffix_parts.append("norm" if normalized else "nonorm")
        suffix = "_" + "_".join(suffix_parts)

        base_filename = Path(self.exportDir) / f"ClusteringTest{suffix}"
    
        # Guardar imagen
        image_filename = base_filename.with_suffix(".png")
        counter = 1
        while image_filename.exists():
            image_filename = base_filename.with_name(f"{base_filename.stem}-{counter}").with_suffix(".png")
            counter += 1
        plt.savefig(image_filename)
        plt.close()

    # Guardar Excel
        excel_filename = image_filename.with_suffix(".xlsx")
        counter = 1
        while excel_filename.exists():
            excel_filename = excel_filename.with_name(f"{excel_filename.stem}-{counter}").with_suffix(".xlsx")
        counter += 1
        test_results_df.to_excel(excel_filename, index=False)

        QMessageBox.information(self, "Clustering Test completado", f"Gráfica guardada en '{image_filename}' y resultados en '{excel_filename}'")



if __name__ == '__main__':
    try:
        app = QApplication([])
        window = SemanticAnalysisApp()
        window.show()
        app.exec()
    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        with open("error_log.txt", "w", encoding="utf-8") as f:
            print(error_msg)
            f.write(error_msg)
