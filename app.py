"""
🌱 Predictor de Huella de Carbono Industrial
App Streamlit · Programa IA · UM
Mgter. Mara Destéfanis

Carga el modelo Random Forest entrenado en el notebook y permite a los alumnos
ingresar los datos de su planta para obtener una predicción de huella de CO2e.
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import json
import matplotlib.pyplot as plt

# ============================================================
# CONFIGURACIÓN
# ============================================================
st.set_page_config(
    page_title="Predictor Huella de Carbono",
    page_icon="🌱",
    layout="centered",
)

# Paleta consistente con el resto del programa
COLOR_PRIMARIO = "#27AE60"   # verde sustentabilidad
COLOR_SECUNDARIO = "#C0392B" # rojo terracota (alineado con la PPT)
COLOR_NEUTRO = "#2C3E50"

# ============================================================
# CARGA DEL MODELO Y RANGOS
# ============================================================
@st.cache_resource
def cargar_modelo():
    """Carga el pipeline entrenado y los rangos de features."""
    modelo = joblib.load("modelo_huella_carbono.pkl")
    with open("rangos_features.json") as f:
        rangos = json.load(f)
    return modelo, rangos

try:
    modelo, rangos = cargar_modelo()
except FileNotFoundError:
    st.error(
        "❌ No se encontró el modelo. "
        "Primero corré el notebook `Clase4_Huella_Carbono_ML.ipynb` "
        "para generar `modelo_huella_carbono.pkl` y `rangos_features.json`."
    )
    st.stop()

# ============================================================
# UI: ENCABEZADO
# ============================================================
st.title("🌱 Predictor de Huella de Carbono Industrial")
st.markdown(
    "Estimación de emisiones anuales de CO₂ equivalente para una planta industrial, "
    "basada en un modelo Random Forest entrenado con 800 plantas de LATAM."
)
st.markdown("---")

# ============================================================
# SIDEBAR: INPUTS DEL USUARIO
# ============================================================
st.sidebar.header("⚙️ Parámetros de la planta")
st.sidebar.markdown("Ajustá los valores según tu caso:")

# Variables categóricas
sector = st.sidebar.selectbox(
    "Sector industrial",
    options=rangos['sectores'],
    index=rangos['sectores'].index('alimentos'),  # default
    help="Sector productivo principal de la planta",
)

pais = st.sidebar.selectbox(
    "País",
    options=rangos['paises'],
    index=rangos['paises'].index('AR'),
    help="País donde opera la planta (afecta el factor de emisión del grid eléctrico)",
)

st.sidebar.markdown("##### 🏭 Operación")

empleados = st.sidebar.number_input(
    "Empleados",
    min_value=int(rangos['empleados']['min']),
    max_value=int(rangos['empleados']['max']),
    value=int(rangos['empleados']['median']),
    step=10,
)

superficie_m2 = st.sidebar.number_input(
    "Superficie (m²)",
    min_value=int(rangos['superficie_m2']['min']),
    max_value=int(rangos['superficie_m2']['max']),
    value=int(rangos['superficie_m2']['median']),
    step=500,
)

antiguedad_anios = st.sidebar.slider(
    "Antigüedad de la planta (años)",
    min_value=int(rangos['antiguedad_anios']['min']),
    max_value=int(rangos['antiguedad_anios']['max']),
    value=int(rangos['antiguedad_anios']['median']),
)

produccion_ton_anual = st.sidebar.number_input(
    "Producción anual (toneladas)",
    min_value=int(rangos['produccion_ton_anual']['min']),
    max_value=int(rangos['produccion_ton_anual']['max']),
    value=int(rangos['produccion_ton_anual']['median']),
    step=500,
)

st.sidebar.markdown("##### ⚡ Energía")

consumo_electricidad_MWh = st.sidebar.number_input(
    "Electricidad anual (MWh)",
    min_value=int(rangos['consumo_electricidad_MWh']['min']),
    max_value=int(rangos['consumo_electricidad_MWh']['max']),
    value=int(rangos['consumo_electricidad_MWh']['median']),
    step=100,
)

consumo_gas_m3 = st.sidebar.number_input(
    "Gas natural anual (m³)",
    min_value=int(rangos['consumo_gas_m3']['min']),
    max_value=int(rangos['consumo_gas_m3']['max']),
    value=int(rangos['consumo_gas_m3']['median']),
    step=1000,
)

consumo_diesel_litros = st.sidebar.number_input(
    "Diesel anual (litros)",
    min_value=int(rangos['consumo_diesel_litros']['min']),
    max_value=int(rangos['consumo_diesel_litros']['max']),
    value=int(rangos['consumo_diesel_litros']['median']),
    step=500,
)

pct_energia_renovable = st.sidebar.slider(
    "Energía renovable (% del consumo eléctrico)",
    min_value=0,
    max_value=100,
    value=int(rangos['pct_energia_renovable']['median']),
    help="Porcentaje del consumo eléctrico cubierto con renovables propias o PPAs verdes",
)

tiene_cogeneracion = st.sidebar.checkbox("Tiene cogeneración", value=False)

# ============================================================
# PREDICCIÓN
# ============================================================
# Armar dataframe con la misma estructura que el modelo espera
input_df = pd.DataFrame([{
    'sector': sector,
    'pais': pais,
    'empleados': empleados,
    'superficie_m2': superficie_m2,
    'antiguedad_anios': antiguedad_anios,
    'produccion_ton_anual': produccion_ton_anual,
    'consumo_electricidad_MWh': consumo_electricidad_MWh,
    'consumo_gas_m3': consumo_gas_m3,
    'consumo_diesel_litros': consumo_diesel_litros,
    'pct_energia_renovable': float(pct_energia_renovable),
    'tiene_cogeneracion': int(tiene_cogeneracion),
}])

prediccion = modelo.predict(input_df)[0]

# ============================================================
# RESULTADO PRINCIPAL
# ============================================================
st.markdown("### 📊 Predicción")

col1, col2, col3 = st.columns(3)

col1.metric(
    label="Huella estimada",
    value=f"{prediccion:,.0f} tCO₂e/año",
)

# Intensidad por tonelada producida
intensidad = prediccion / produccion_ton_anual if produccion_ton_anual > 0 else 0
col2.metric(
    label="Intensidad",
    value=f"{intensidad:.2f} tCO₂e/ton",
    help="Toneladas de CO₂e por tonelada producida",
)

# Equivalente en autos por año (1 auto promedio = ~4.6 tCO2e/año)
autos_equivalentes = prediccion / 4.6
col3.metric(
    label="Equivale a",
    value=f"{autos_equivalentes:,.0f} autos/año",
    help="1 auto promedio emite ~4.6 tCO₂e/año",
)

# ============================================================
# GRÁFICO: descomposición estimada por fuente
# ============================================================
st.markdown("### 🔬 Descomposición estimada por fuente")
st.markdown(
    "*Estimación usando factores de emisión típicos. La predicción real del modelo "
    "puede diferir un poco de la suma directa porque el modelo aprendió patrones "
    "no-lineales (eficiencia por antigüedad, sinergia de cogeneración, etc.).*"
)

# Factores simplificados (los mismos que usamos al generar los datos)
F_GAS = 2.02      # kgCO2e/m3
F_DIESEL = 2.68   # kgCO2e/litro
GRID_FACTORS = {
    'AR': 0.367, 'BR': 0.106, 'CL': 0.418, 'UY': 0.137, 'MX': 0.494,
}
SECTOR_PROCESS = {
    'cemento': 850, 'acero': 1850, 'quimica': 480,
    'papel': 320, 'alimentos': 180, 'textil': 220,
}

emisiones = {
    'Electricidad (Scope 2)':
        consumo_electricidad_MWh * 1000 * (1 - pct_energia_renovable / 100)
        * GRID_FACTORS[pais] / 1000,
    'Gas natural (Scope 1)':
        consumo_gas_m3 * F_GAS / 1000,
    'Diesel (Scope 1)':
        consumo_diesel_litros * F_DIESEL / 1000,
    'Proceso productivo (Scope 1)':
        produccion_ton_anual * SECTOR_PROCESS[sector] / 1000,
}

# Plot
fig, ax = plt.subplots(figsize=(9, 4.5))
fuentes = list(emisiones.keys())
valores = list(emisiones.values())
colores = [COLOR_PRIMARIO, '#E67E22', '#5D6D7E', COLOR_SECUNDARIO]

barras = ax.barh(fuentes, valores, color=colores, edgecolor='white', linewidth=1.5)

# Etiquetas en cada barra
total_estimado = sum(valores)
for barra, valor in zip(barras, valores):
    pct = (valor / total_estimado * 100) if total_estimado > 0 else 0
    ax.text(
        barra.get_width() + max(valores) * 0.01,
        barra.get_y() + barra.get_height() / 2,
        f"{valor:,.0f} tCO₂e ({pct:.0f}%)",
        va='center', fontsize=10,
    )

ax.set_xlabel("tCO₂e/año")
ax.set_title("Aporte de cada fuente al total de emisiones",
             fontsize=12, fontweight='bold', pad=15)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.set_xlim(0, max(valores) * 1.25)

plt.tight_layout()
st.pyplot(fig)

# ============================================================
# COMPARACIÓN CONTRA EL SECTOR
# ============================================================
st.markdown("### 📈 Comparación con tu sector")

# Cargar dataset de referencia para comparar
try:
    df_ref = pd.read_csv("huella_carbono_industrial.csv")
    sector_data = df_ref[df_ref['sector'] == sector]['huella_tCO2e_anual']
    p25, p50, p75 = sector_data.quantile([0.25, 0.50, 0.75])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Tu planta", f"{prediccion:,.0f}", help="tCO₂e/año (predicho)")
    col2.metric("P25 sector", f"{p25:,.0f}", help="25% del sector emite menos que esto")
    col3.metric("Mediana sector", f"{p50:,.0f}", help="Mitad del sector está debajo")
    col4.metric("P75 sector", f"{p75:,.0f}", help="25% del sector emite más que esto")

    # Mensaje contextual
    if prediccion < p25:
        st.success(f"✅ Tu planta está en el **25% más eficiente** del sector {sector}.")
    elif prediccion < p50:
        st.info(f"🔵 Tu planta está **por debajo de la mediana** del sector {sector}.")
    elif prediccion < p75:
        st.warning(f"🟡 Tu planta está **por encima de la mediana** del sector {sector}.")
    else:
        st.error(f"🔴 Tu planta está en el **25% más emisor** del sector {sector}. Hay margen para optimizar.")

except FileNotFoundError:
    st.info("ℹ️ Subí `huella_carbono_industrial.csv` para ver la comparación con el sector.")

# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.markdown(
    "*App didáctica · Programa IA · UM · Los factores de emisión son simplificaciones "
    "pedagógicas. Para reportes oficiales usar bases de datos certificadas (Ecoinvent, "
    "DEFRA, IPCC).*"
)
