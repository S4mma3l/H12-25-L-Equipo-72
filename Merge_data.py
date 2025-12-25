import pandas as pd
import glob
import os
import sys

# --- CONFIGURACION DE RUTAS ---
# Definimos las rutas de forma dinámica para compatibilidad entre sistemas operativos
RAW_DATA_DIR = os.path.join('data', 'raw')
PROCESSED_DATA_FILE = os.path.join('data', 'processed', 'dataset_unificado.csv')

def normalize_sentiment(label):
    """
    Estandariza las etiquetas de sentimiento a un formato único (Español Capitalizado).
    Esto es crucial porque los modelos de ML necesitan consistencia en las clases.
    
    Args:
        label (str): La etiqueta cruda (ej: 'positive', 'POS', 'Positivo').
    Returns:
        str: Etiqueta normalizada o None si no es reconocida.
    """
    if not isinstance(label, str):
        return None
    
    # Convertimos a minúsculas y quitamos espacios para comparar
    label_lower = label.lower().strip()
    
    # Mapeo de sinónimos a la clase estándar
    if label_lower in ['positive', 'positivo', 'pos']:
        return 'Positivo'
    elif label_lower in ['negative', 'negativo', 'neg']:
        return 'Negativo'
    elif label_lower in ['neutral', 'neutro', 'neu']:
        return 'Neutro'
    return None

def process_file(filepath):
    """
    Procesa un archivo individual: detecta el formato, renombra columnas y añade el origen.
    """
    filename = os.path.basename(filepath)
    print(f"[INFO] Iniciando procesamiento del archivo: {filename}")
    
    df = None
    # Intento 1: Lectura estándar con separador punto y coma (común en CSVs en español)
    try:
        df = pd.read_csv(filepath, sep=';', encoding='utf-8')
        # Si pandas lee todo en una sola columna, el separador era incorrecto
        if len(df.columns) < 2:
            raise ValueError("Posible error de separador")
    except Exception:
        # Intento 2: Lectura con separador coma (estándar inglés)
        try:
            print(f"[DEBUG] Reintentando lectura de {filename} con separador coma...")
            df = pd.read_csv(filepath, sep=',', encoding='utf-8')
        except Exception:
            # Intento 3: Cambio de codificación (para archivos antiguos de Windows)
            print(f"[DEBUG] Reintentando lectura de {filename} con encoding latin-1...")
            try:
                df = pd.read_csv(filepath, sep=';', encoding='latin-1')
            except Exception as e:
                print(f"[ERROR] No se pudo leer el archivo {filename}. Razón: {e}")
                return None

    # Normalización de nombres de columnas para trabajar con un estándar
    df.columns = df.columns.str.strip().str.lower()
    
    # Diccionario de traducción de columnas (Mapeo: nombre_viejo -> nombre_nuevo)
    rename_map = {
        'comentario': 'texto',
        'text': 'texto',
        'review': 'texto',
        'etiqueta': 'sentimiento',
        'label': 'sentimiento',
        'sentiment': 'sentimiento',
        'source': 'origen_dato' # Si ya existe una columna source, la usamos
    }
    df.rename(columns=rename_map, inplace=True)

    # Verificamos que existan las columnas mínimas necesarias
    if 'texto' not in df.columns or 'sentimiento' not in df.columns:
        print(f"[WARN] El archivo {filename} no tiene las columnas requeridas (texto, sentimiento). Se omite.")
        return None

    # --- TRAZABILIDAD DE LA INFORMACION ---
    # Si el archivo no traía columna de origen, la creamos usando el nombre del archivo
    if 'origen_dato' not in df.columns:
        df['origen_dato'] = filename

    # Retornamos solo las columnas que nos interesan para el dataset final
    return df[['texto', 'sentimiento', 'origen_dato']]

def merge_data():
    """
    Función principal ETL (Extract, Transform, Load).
    Unifica múltiples fuentes de datos en un solo archivo maestro limpio.
    """
    # 1. Validación de estructura de carpetas
    if not os.path.exists(RAW_DATA_DIR):
        print(f"[ERROR] Directorio de datos crudos no encontrado: {RAW_DATA_DIR}")
        sys.exit(1)

    all_files = glob.glob(os.path.join(RAW_DATA_DIR, "*.csv"))
    if not all_files:
        print(f"[ERROR] No hay archivos CSV en {RAW_DATA_DIR}")
        sys.exit(1)

    # 2. Procesamiento iterativo de archivos
    df_list = []
    for f in all_files:
        df_clean = process_file(f)
        if df_clean is not None:
            df_list.append(df_clean)

    if not df_list:
        print("[ERROR] No se generaron datos válidos para unir.")
        sys.exit(1)

    # 3. Unificación (Merge)
    print("[INFO] Unificando datasets en memoria...")
    full_df = pd.concat(df_list, axis=0, ignore_index=True)
    
    # 4. Limpieza de Datos (Data Cleaning)
    total_inicial = len(full_df)
    
    # Eliminar filas vacías en campos críticos
    full_df.dropna(subset=['texto', 'sentimiento'], inplace=True)
    
    # Normalizar etiquetas de sentimiento
    full_df['sentimiento'] = full_df['sentimiento'].apply(normalize_sentiment)
    
    # Eliminar filas donde el sentimiento no pudo ser normalizado (datos sucios)
    full_df.dropna(subset=['sentimiento'], inplace=True)
    
    # Eliminar duplicados exactos (mismo texto) para evitar sesgos en el entrenamiento
    full_df.drop_duplicates(subset=['texto'], inplace=True)

    total_final = len(full_df)
    print(f"[INFO] Limpieza finalizada. Registros válidos: {total_final} (de {total_inicial} originales).")
    print("[INFO] Distribución de clases resultante:")
    print(full_df['sentimiento'].value_counts())

    # 5. Guardado (Persistencia)
    os.makedirs(os.path.dirname(PROCESSED_DATA_FILE), exist_ok=True)
    full_df.to_csv(PROCESSED_DATA_FILE, index=False, encoding='utf-8')
    print(f"[EXITO] Dataset maestro generado en: {PROCESSED_DATA_FILE}")

if __name__ == "__main__":
    merge_data()