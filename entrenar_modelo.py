"""
Entrena el modelo Random Forest y exporta los archivos necesarios para la app.
Ejecutar UNA SOLA VEZ desde la línea de comandos:

    python entrenar_modelo.py

Genera dos archivos en la carpeta actual:
- modelo_huella_carbono.pkl  (el modelo entrenado, ~3 MB)
- rangos_features.json       (rangos de las variables para los sliders)
"""

import json
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def main():
    # 1. Cargar datos
    print("Cargando dataset...")
    df = pd.read_csv("huella_carbono_industrial.csv")
    print(f"   {len(df)} plantas cargadas")

    # 2. Separar features y target
    X = df.drop(columns=["huella_tCO2e_anual"])
    y = df["huella_tCO2e_anual"]

    cols_num = X.select_dtypes(include=[np.number]).columns.tolist()
    cols_cat = X.select_dtypes(include=["object"]).columns.tolist()

    # 3. Train/test split (mismo seed que el notebook para reproducibilidad)
    X_train, _, y_train, _ = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=X["sector"]
    )

    # 4. Definir pipeline (preprocesamiento + modelo)
    preprocesador = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), cols_num),
            ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), cols_cat),
        ]
    )

    pipeline = Pipeline(
        [
            ("preproc", preprocesador),
            ("modelo", RandomForestRegressor(
                n_estimators=200,
                max_depth=15,
                min_samples_leaf=3,
                random_state=42,
                n_jobs=-1,
            )),
        ]
    )

    # 5. Entrenar
    print("Entrenando Random Forest...")
    pipeline.fit(X_train, y_train)
    print("   Modelo entrenado")

    # 6. Guardar el modelo
    joblib.dump(pipeline, "modelo_huella_carbono.pkl")
    print("OK modelo_huella_carbono.pkl guardado")

    # 7. Guardar los rangos (para los sliders/inputs de la app)
    rangos = {
        col: {
            "min": float(df[col].min()),
            "max": float(df[col].max()),
            "median": float(df[col].median()),
        }
        for col in cols_num
    }
    rangos["sectores"] = sorted(df["sector"].unique().tolist())
    rangos["paises"] = sorted(df["pais"].unique().tolist())

    with open("rangos_features.json", "w", encoding="utf-8") as f:
        json.dump(rangos, f, indent=2, ensure_ascii=False)

    print("OK rangos_features.json guardado")
    print("\nListo. Ya podes correr la app con:  streamlit run app.py")


if __name__ == "__main__":
    main()
