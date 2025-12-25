import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import joblib
import os
import re
import sys
import time
import warnings

# Ignoramos advertencias para mantener la consola limpia durante el entrenamiento
warnings.filterwarnings("ignore")

# --- CONFIGURACION DE RUTAS ---
DATA_FILE = os.path.join('data', 'processed', 'dataset_unificado.csv')
MODELS_DIR = 'models'
MODEL_FILE = os.path.join(MODELS_DIR, 'sentiment_model.joblib')
VECTORIZER_FILE = os.path.join(MODELS_DIR, 'tfidf_vectorizer.joblib')

def clean_text(text):
    """
    Funcion de limpieza de texto para NLP.
    Normaliza el texto eliminando ruido pero manteniendo la estructura semantica.
    """
    if not isinstance(text, str):
        return ""
    # Mantiene letras, numeros, tildes y puntuacion basica
    text_cleaned = re.sub(r'[^a-zA-Z0-9áéíóúÁÉÍÓÚñÑ\s\.,!?]', '', text)
    # Elimina espacios multiples
    text_cleaned = re.sub(r'\s+', ' ', text_cleaned)
    return text_cleaned.lower().strip()

def train():
    # 1. Validacion de Archivo
    if not os.path.exists(DATA_FILE):
        print(f"[ERROR] Dataset no encontrado en: {DATA_FILE}")
        print("Ejecute primero 'python merge_data.py' para generar los datos.")
        sys.exit(1)

    print(f"[INFO] Cargando dataset maestro desde {DATA_FILE}...")
    df = pd.read_csv(DATA_FILE)
    
    # 2. Limpieza de Datos
    print("[INFO] Aplicando limpieza de texto avanzada...")
    df['texto'] = df['texto'].apply(clean_text)
    # Filtramos textos muy cortos que no aportan informacion (menos de 2 letras)
    df = df[df['texto'].str.len() > 2]

    print(f"[INFO] Registros validos para entrenamiento: {len(df)}")

    # 3. Division de Datos (Estratificada)
    # 'stratify=y' garantiza que el set de prueba tenga la misma proporcion de Positivo/Negativo/Neutro
    X_raw = df['texto']
    y = df['sentimiento']
    
    X_train_raw, X_test_raw, y_train, y_test = train_test_split(
        X_raw, y, test_size=0.2, random_state=42, stratify=y
    )

    # 4. Vectorizacion (TF-IDF)
    # Convertimos el texto en numeros. 
    # max_features=5000: Aumentamos el vocabulario para capturar mas matices.
    print("[INFO] Vectorizando textos (TF-IDF)...")
    vectorizer = TfidfVectorizer(
        min_df=3,           # Ignorar palabras que aparecen en menos de 3 comentarios
        max_df=0.9,         # Ignorar palabras excesivamente comunes
        ngram_range=(1, 2), # Analizar palabras sueltas y pares de palabras
        max_features=5000   
    )
    
    X_train = vectorizer.fit_transform(X_train_raw)
    X_test = vectorizer.transform(X_test_raw)

    # 5. Optimizacion de Modelo (GridSearch)
    print("[INFO] Buscando la mejor configuracion del modelo (GridSearch)...")
    
    # CORRECCION: Eliminado 'multi_class' ya que sklearn lo maneja automaticamente ahora.
    param_grid = {
        'C': [0.1, 1.0, 5.0, 10.0],       # Controla la regularizacion (evita memorizar datos)
        'solver': ['lbfgs', 'newton-cg']  # Algoritmos optimizados para clasificacion de texto
    }

    # class_weight='balanced': Fuerza al modelo a prestar atencion a las clases con menos datos (Neutro)
    base_model = LogisticRegression(class_weight='balanced', max_iter=1000, random_state=42)

    grid_search = GridSearchCV(base_model, param_grid, cv=5, scoring='accuracy', n_jobs=-1)
    
    start_time = time.time()
    grid_search.fit(X_train, y_train)
    end_time = time.time()

    best_model = grid_search.best_estimator_
    print(f"[EXITO] Entrenamiento finalizado en {end_time - start_time:.2f} segundos.")
    print(f"[INFO] Mejores parametros: {grid_search.best_params_}")

    # 6. Evaluacion de Resultados
    print("\n" + "="*60)
    print("REPORTE DE CALIDAD DEL MODELO")
    print("="*60)
    
    predictions = best_model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    
    print(f"Exactitud Global (Accuracy): {accuracy:.2%}")
    print("\nDetalle por Sentimiento:")
    print(classification_report(y_test, predictions))
    
    print("Matriz de Confusion (Filas=Realidad, Columnas=Prediccion):")
    print(confusion_matrix(y_test, predictions))
    print("="*60 + "\n")

    # 7. Guardado de Archivos
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)

    joblib.dump(best_model, MODEL_FILE)
    joblib.dump(vectorizer, VECTORIZER_FILE)
    print(f"[EXITO] Modelo guardado en '{MODELS_DIR}'. Listo para usar en la API.")

if __name__ == "__main__":
    train()