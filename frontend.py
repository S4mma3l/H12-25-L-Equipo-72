import streamlit as st
import requests
import time
import json

# --- CONFIGURACION GENERAL ---
st.set_page_config(
    page_title="Análisis de Sentimientos de Feedbacks",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Endpoint del API Backend
API_URL = "http://127.0.0.1:8000/predict"

# --- ESTILOS CSS (MODO CLARO + TIPOGRAFIA GRANDE) ---
st.markdown("""
    <style>
    /* Importacion de fuente Google (Poppins para titulos, Inter para texto) */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Poppins:wght@700&display=swap');

    /* 1. FONDO DEGRADADO CLARO (Light Gradient) */
    .stApp {
        background-color: #f8fafc; /* Fondo base casi blanco */
        background-image: 
            radial-gradient(at 0% 0%, hsla(215, 98%, 61%, 0.15) 0, transparent 50%), 
            radial-gradient(at 50% 0%, hsla(256, 96%, 67%, 0.15) 0, transparent 50%), 
            radial-gradient(at 100% 0%, hsla(192, 100%, 50%, 0.15) 0, transparent 50%);
        background-attachment: fixed;
        background-size: cover;
    }

    /* Tipografia Global - Color Oscuro para contraste */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        color: #1e293b; /* Gris oscuro elegante */
    }

    #MainMenu, footer, header {visibility: hidden;}

    /* 2. CONTENEDOR PRINCIPAL (Papel Digital) */
    .main-container {
        background: rgba(255, 255, 255, 0.7);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.8);
        padding: 50px;
        border-radius: 24px;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.05);
        margin-top: 10px;
    }

    /* Titulos */
    .title-text {
        font-family: 'Poppins', sans-serif;
        font-size: 42px;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 5px;
        text-align: center;
        background: -webkit-linear-gradient(45deg, #2563eb, #7c3aed);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .subtitle-text {
        font-size: 16px;
        color: #64748b;
        text-align: center;
        margin-bottom: 40px;
        font-weight: 400;
    }

    /* 3. INPUT DE TEXTO (GRANDE Y CLARO) */
    .stTextArea textarea {
        background-color: #ffffff !important;
        color: #334155 !important; /* Texto gris oscuro */
        border: 2px solid #e2e8f0 !important;
        border-radius: 12px !important;
        font-size: 18px !important; /* Letra mas grande */
        line-height: 1.6 !important;
        padding: 20px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.01) !important;
        transition: all 0.3s ease;
    }
    .stTextArea textarea:focus {
        border-color: #6366f1 !important; /* Borde violeta al escribir */
        box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.1) !important;
    }
    .stTextArea label { display: none; }

    /* 4. BOTON (GRANDE Y LLAMATIVO) */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        border: none;
        color: white;
        padding: 16px;
        font-size: 18px;
        font-weight: 600;
        border-radius: 12px;
        cursor: pointer;
        transition: transform 0.2s, box-shadow 0.2s;
        box-shadow: 0 4px 14px 0 rgba(124, 58, 237, 0.3);
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px 0 rgba(124, 58, 237, 0.4);
        color: white;
    }

    /* 5. TARJETA DE RESULTADOS */
    .result-box {
        margin-top: 30px;
        padding: 30px;
        background: #ffffff;
        border-radius: 16px;
        border: 1px solid #f1f5f9;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
        display: flex;
        justify-content: space-between;
        align-items: center;
        animation: slideUp 0.5s ease-out;
    }

    @keyframes slideUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .metric-label {
        font-size: 12px;
        text-transform: uppercase;
        font-weight: 700;
        color: #94a3b8;
        letter-spacing: 1px;
        margin-bottom: 5px;
    }

    .metric-value {
        font-family: 'Poppins', sans-serif;
        font-size: 36px; /* Resultado muy grande */
        font-weight: 700;
    }

    .confidence-box {
        text-align: right;
    }
    
    .confidence-val {
        font-size: 22px;
        font-weight: 700;
        color: #475569;
    }

    /* Expander JSON */
    .streamlit-expanderHeader {
        color: #64748b !important;
        font-size: 14px !important;
        background-color: transparent !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- INTERFAZ GRAFICA ---

st.markdown('<div class="main-container">', unsafe_allow_html=True)
st.markdown('<div class="title-text">Sentiment AI</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle-text">Analiza opiniones de clientes con Inteligencia Artificial Avanzada</div>', unsafe_allow_html=True)

# Formulario (Altura aumentada a 200px)
input_text = st.text_area(
    "Input",
    height=200, 
    placeholder="Escribe o pega aquí la reseña completa del cliente..."
)

st.write("") # Espaciado

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    analyze_btn = st.button("ANALIZAR TEXTO")

# Logica
if analyze_btn:
    if not input_text.strip():
        st.warning("⚠️ Por favor, ingresa un texto para analizar.")
    else:
        with st.spinner("Procesando con IA..."):
            try:
                payload = {"text": input_text}
                
                # Llamada API
                response = requests.post(API_URL, json=payload, timeout=8)
                
                if response.status_code == 200:
                    data = response.json()
                    sentiment = data.get('prevision', 'Desconocido')
                    prob = data.get('probabilidad', 0.0)
                    
                    # Colores Vibrantes y Claros
                    color_map = {
                        "Positivo": "#10b981", # Emerald Green
                        "Negativo": "#ef4444", # Red
                        "Neutro": "#6366f1"    # Indigo (Para Neutro se ve elegante)
                    }
                    res_color = color_map.get(sentiment, "#334155")

                    # --- TARJETA DE RESULTADO ---
                    st.markdown(f"""
                        <div class="result-box">
                            <div>
                                <div class="metric-label">Clasificación</div>
                                <div class="metric-value" style="color: {res_color};">{sentiment}</div>
                            </div>
                            <div class="confidence-box">
                                <div class="metric-label">Confianza</div>
                                <div class="confidence-val">{prob*100:.1f}%</div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # --- JSON ---
                    st.write("")
                    with st.expander("Ver Datos Técnicos (JSON)"):
                        st.json(data)

                else:
                    st.error(f"Error del servidor (Código {response.status_code})")
            
            except requests.exceptions.ConnectionError:
                st.error("Error: No se pudo conectar con el servidor Backend.")
            except Exception as e:
                st.error(f"Error inesperado: {e}")

st.markdown('</div>', unsafe_allow_html=True)