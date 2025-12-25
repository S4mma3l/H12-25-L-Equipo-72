from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from contextlib import asynccontextmanager
import joblib
import os
import sys

# --- RUTAS DE ARTEFACTOS ---
MODELS_DIR = 'models'
MODEL_PATH = os.path.join(MODELS_DIR, 'sentiment_model.joblib')
VECT_PATH = os.path.join(MODELS_DIR, 'tfidf_vectorizer.joblib')

# Variable global para mantener los modelos en memoria RAM
ml_models = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestor de contexto del ciclo de vida de la aplicación.
    Se ejecuta al iniciar el servidor para cargar los modelos en memoria una sola vez.
    Esto evita la latencia de cargar archivos en cada petición.
    """
    if os.path.exists(MODEL_PATH) and os.path.exists(VECT_PATH):
        try:
            print("[SISTEMA] Iniciando carga de modelos de Inteligencia Artificial...")
            ml_models["model"] = joblib.load(MODEL_PATH)
            ml_models["vectorizer"] = joblib.load(VECT_PATH)
            print("[SISTEMA] Modelos cargados exitosamente. API lista para inferencia.")
        except Exception as e:
            print(f"[ERROR CRITICO] Fallo al cargar los modelos: {e}")
            ml_models["model"] = None
    else:
        print("[ALERTA] No se encontraron archivos de modelo. La API no podrá realizar predicciones.")
        ml_models["model"] = None
        ml_models["vectorizer"] = None
    
    yield
    
    # Limpieza de recursos al apagar el servidor
    ml_models.clear()
    print("[SISTEMA] Recursos liberados. Apagando servidor.")

# Definición de la aplicación FastAPI
app = FastAPI(
    title="API Corporativa de Análisis de Sentimientos",
    description="Microservicio REST para la clasificación automatizada de feedback de clientes.",
    version="2.0.0",
    lifespan=lifespan
)

# --- MODELOS DE DATOS (DTOs) ---
# Usamos Pydantic para validar estrictamente los datos de entrada y salida

class SentimentRequest(BaseModel):
    text: str = Field(
        ..., 
        min_length=2, 
        max_length=5000, 
        description="Texto del comentario a analizar. Debe contener entre 2 y 5000 caracteres."
    )

class SentimentResponse(BaseModel):
    prevision: str = Field(..., description="Clasificación del sentimiento: Positivo, Negativo o Neutro.")
    probabilidad: float = Field(..., description="Puntuación de confianza del modelo (0.0 a 1.0).")
    mensaje: str = Field(..., description="Mensaje de estado del sistema.")

# --- ENDPOINTS ---

@app.get("/health", tags=["Monitoreo"])
def health_check():
    """Endpoint para verificar la salud del servicio (Health Check)."""
    return {
        "status": "online",
        "model_loaded": ml_models["model"] is not None
    }

@app.post("/predict", response_model=SentimentResponse, tags=["Inferencia"])
def predict_sentiment(request: SentimentRequest):
    """
    Endpoint principal. Recibe un texto y devuelve la clasificación de sentimiento.
    """
    # Verificación de seguridad: ¿Está el modelo listo?
    if not ml_models["model"] or not ml_models["vectorizer"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Servicio de IA no disponible temporalmente (Modelos no cargados)."
        )

    try:
        model = ml_models["model"]
        vectorizer = ml_models["vectorizer"]

        # Paso 1: Transformar texto a vector numérico
        vectorized_text = vectorizer.transform([request.text])

        # Paso 2: Realizar la predicción
        prediction_label = model.predict(vectorized_text)[0]
        
        # Paso 3: Calcular la probabilidad (confianza)
        prediction_proba = float(model.predict_proba(vectorized_text).max())

        # Paso 4: Construir respuesta JSON estandarizada
        return SentimentResponse(
            prevision=prediction_label,
            probabilidad=round(prediction_proba, 4),
            mensaje="Procesamiento exitoso"
        )

    except Exception as e:
        # Log interno del error
        print(f"[ERROR INTERNO] {str(e)}")
        # Respuesta genérica al cliente por seguridad
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor durante el análisis."
        )