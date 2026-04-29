# 🌱 Clase 4 · Predicción de Huella de Carbono Industrial con ML

**Programa IA · Universidad de Mendoza**
*Mgter. Mara Destéfanis*

---

## 📦 Contenido del paquete

| Archivo | Descripción |
|---|---|
| `Clase4_Huella_Carbono_ML.ipynb` | Notebook principal con EDA + 3 modelos comparados |
| `huella_carbono_industrial.csv` | Dataset sintético de 800 plantas industriales LATAM |
| `app.py` | App Streamlit para predecir la huella de tu planta |
| `requirements.txt` | Dependencias Python |
| `generar_dataset.py` | Script generador del dataset (por si lo querés regenerar) |

Después de correr el notebook se generan automáticamente:
- `modelo_huella_carbono.pkl` · pipeline entrenado (Random Forest)
- `rangos_features.json` · rangos min/max/mediana de cada variable

---

## 🚀 Cómo usarlo

### Opción A · Notebook en Google Colab (recomendado para clase)

1. Abrir [colab.research.google.com](https://colab.research.google.com/)
2. *File → Upload notebook* → seleccionar `Clase4_Huella_Carbono_ML.ipynb`
3. Subir también `huella_carbono_industrial.csv` al mismo entorno (panel izquierdo, ícono de carpeta)
4. *Runtime → Run all* — corre todo en ~2 minutos

### Opción B · Local

```bash
# 1. Crear entorno virtual (opcional pero recomendado)
python -m venv venv
source venv/bin/activate    # Linux/Mac
# venv\Scripts\activate     # Windows

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Correr el notebook (genera el modelo .pkl)
jupyter notebook Clase4_Huella_Carbono_ML.ipynb

# 4. Levantar la app Streamlit
streamlit run app.py
```

La app se abre automáticamente en `http://localhost:8501`.

---

## 🎯 Objetivos pedagógicos

Después de esta clase los alumnos saben:

1. **Conceptos de huella de carbono** · GHG Protocol, Scopes 1/2/3, factores de emisión
2. **Pipeline de ML completo** · EDA → preparación → entrenamiento → evaluación → deploy
3. **Trade-offs entre modelos** · cuándo usar Lineal vs Ridge vs Random Forest
4. **Lectura crítica de métricas** · R² no es el único criterio; MAPE puede dar otra historia
5. **Feature importance** · qué variables predicen mejor y validación con sentido común físico
6. **Productizar un modelo** · exportar con joblib y consumir en una app real

---

## ⚠️ Disclaimer

Los factores de emisión usados son **simplificaciones pedagógicas** basadas en literatura abierta (DEFRA, IPCC). Para reportes oficiales (CDP, ISO 14064, GRI) usar bases de datos certificadas como Ecoinvent, GaBi, o factores nacionales actualizados.

---

## 📚 Recursos para profundizar

- **GHG Protocol** · https://ghgprotocol.org/
- **Our World in Data · CO₂** · https://github.com/owid/co2-data
- **DEFRA UK Conversion Factors 2024** · https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2024
- **IPCC Emission Factor Database** · https://www.ipcc-nggip.iges.or.jp/EFDB/main.php
- **Streamlit docs** · https://docs.streamlit.io/
