"""
Generador de dataset sintético: Huella de carbono industrial
Programa IA · UM · Mgter. Mara Destéfanis

Genera ~800 plantas industriales con variables operativas y huella total tCO2e/año
calculada a partir de factores de emisión basados en literatura (DEFRA 2024, IPCC).

Los factores son simplificaciones pedagógicas, NO sirven para reportes oficiales.
"""

import numpy as np
import pandas as pd

np.random.seed(42)
N = 800

# ============================================================
# FACTORES DE EMISIÓN (basados en literatura, simplificados)
# ============================================================

# Factor de emisión de la red eléctrica por país (kgCO2e/kWh)
# Fuente conceptual: IEA + reportes nacionales 2023-2024
GRID_FACTORS = {
    'AR': 0.367,  # Argentina - mix con gas natural
    'BR': 0.106,  # Brasil - matriz hidroeléctrica limpia
    'CL': 0.418,  # Chile - aún con carbón en transición
    'UY': 0.137,  # Uruguay - matriz muy renovable
    'MX': 0.494,  # México - mix con combustibles fósiles
}

# Factor por sector industrial (proceso productivo, kgCO2e por tonelada producida)
# Capturar la huella de proceso: química, calcinación, etc.
SECTOR_PROCESS_FACTORS = {
    'cemento':   850,   # calcinación de caliza emite mucho CO2
    'acero':     1850,  # alto horno, muy intensivo
    'quimica':   480,
    'papel':     320,
    'alimentos': 180,
    'textil':    220,
}

# Factores de combustibles (kgCO2e por unidad)
F_GAS_NATURAL = 2.02     # kgCO2e/m3
F_DIESEL = 2.68           # kgCO2e/litro

# ============================================================
# GENERACIÓN DE VARIABLES PREDICTORAS
# ============================================================

# Sector y país (categóricas)
sectores = list(SECTOR_PROCESS_FACTORS.keys())
paises = list(GRID_FACTORS.keys())

sector = np.random.choice(sectores, N, p=[0.15, 0.10, 0.15, 0.15, 0.25, 0.20])
pais = np.random.choice(paises, N, p=[0.30, 0.25, 0.15, 0.10, 0.20])

# Empleados (lognormal: muchas plantas chicas, pocas grandes)
empleados = np.round(np.random.lognormal(mean=4.5, sigma=0.9, size=N)).astype(int)
empleados = np.clip(empleados, 15, 2500)

# Superficie planta (m2) correlacionada con empleados
superficie_m2 = np.round(empleados * np.random.uniform(20, 80, N) +
                         np.random.normal(0, 1500, N))
superficie_m2 = np.clip(superficie_m2, 500, 200000).astype(int)

# Antigüedad de la planta (años) - influye en eficiencia
antiguedad = np.random.gamma(shape=2.5, scale=8, size=N).round().astype(int)
antiguedad = np.clip(antiguedad, 1, 60)

# Producción anual (toneladas) - depende del sector y tamaño
sector_scale = {
    'cemento': 6.0, 'acero': 4.0, 'quimica': 1.8,
    'papel': 2.2, 'alimentos': 1.5, 'textil': 1.0,
}
escala = np.array([sector_scale[s] for s in sector])
produccion_ton = np.round(empleados * escala * np.random.uniform(20, 60, N)).astype(int)

# Consumo eléctrico (MWh anual) - función de empleados, superficie, sector
intensidad_elec = {
    'cemento': 0.10, 'acero': 0.18, 'quimica': 0.12,
    'papel': 0.09, 'alimentos': 0.06, 'textil': 0.07,
}
consumo_elec_MWh = np.array([
    produccion_ton[i] * intensidad_elec[sector[i]] *
    np.random.uniform(0.85, 1.15)
    for i in range(N)
])
# Plantas más antiguas son menos eficientes
consumo_elec_MWh *= (1 + (antiguedad - 15) * 0.005)
consumo_elec_MWh = np.round(consumo_elec_MWh).astype(int)
consumo_elec_MWh = np.clip(consumo_elec_MWh, 50, None)

# Consumo de gas natural (m3 anuales) - depende del sector
gas_uso = {
    'cemento': 25, 'acero': 35, 'quimica': 18,
    'papel': 15, 'alimentos': 12, 'textil': 8,
}
consumo_gas_m3 = np.array([
    produccion_ton[i] * gas_uso[sector[i]] *
    np.random.uniform(0.7, 1.3)
    for i in range(N)
])
consumo_gas_m3 = np.round(consumo_gas_m3).astype(int)

# Consumo de diesel (litros anuales) - flota propia + generadores
consumo_diesel_L = np.round(
    empleados * np.random.uniform(80, 250, N) +
    superficie_m2 * 0.05 * np.random.uniform(0.5, 1.5, N)
).astype(int)

# % de energía renovable (algunas plantas modernas tienen)
prob_renovable = np.where(antiguedad < 10, 0.4, 0.15)
tiene_renovable = np.random.random(N) < prob_renovable
pct_renovable = np.where(
    tiene_renovable,
    np.random.uniform(10, 60, N),
    0
).round(1)

# Cogeneración (sí/no) - eficiencia adicional
tiene_cogeneracion = (np.random.random(N) < 0.20).astype(int)

# ============================================================
# CÁLCULO DEL TARGET: huella de carbono total tCO2e/año
# ============================================================
# Fórmula: combinación lineal con factores reales + ruido realista

# Scope 1: combustión directa (gas + diesel)
emisiones_gas_kg = consumo_gas_m3 * F_GAS_NATURAL
emisiones_diesel_kg = consumo_diesel_L * F_DIESEL

# Scope 2: electricidad consumida (descontando renovables)
factor_grid = np.array([GRID_FACTORS[p] for p in pais])
elec_neta_kWh = consumo_elec_MWh * 1000 * (1 - pct_renovable / 100)
emisiones_elec_kg = elec_neta_kWh * factor_grid

# Scope 1 (proceso): emisiones del proceso productivo según sector
factor_proceso = np.array([SECTOR_PROCESS_FACTORS[s] for s in sector])
emisiones_proceso_kg = produccion_ton * factor_proceso

# Cogeneración mejora eficiencia ~15%
ajuste_cogen = np.where(tiene_cogeneracion == 1, 0.85, 1.0)

# Suma total + ruido (~5% para representar mediciones imperfectas)
total_kg = (emisiones_gas_kg + emisiones_diesel_kg +
            emisiones_elec_kg + emisiones_proceso_kg) * ajuste_cogen

# Ruido multiplicativo de ±5% (errores de medición típicos)
ruido = np.random.normal(1.0, 0.05, N)
total_kg *= ruido

# Convertir a toneladas y redondear
huella_tCO2e = (total_kg / 1000).round(1)

# ============================================================
# DATAFRAME FINAL
# ============================================================

df = pd.DataFrame({
    'sector':                       sector,
    'pais':                         pais,
    'empleados':                    empleados,
    'superficie_m2':                superficie_m2,
    'antiguedad_anios':             antiguedad,
    'produccion_ton_anual':         produccion_ton,
    'consumo_electricidad_MWh':     consumo_elec_MWh,
    'consumo_gas_m3':               consumo_gas_m3,
    'consumo_diesel_litros':        consumo_diesel_L,
    'pct_energia_renovable':        pct_renovable,
    'tiene_cogeneracion':           tiene_cogeneracion,
    'huella_tCO2e_anual':           huella_tCO2e,
})

# Reordenar para que el target quede al final
print(f"Dataset generado: {len(df)} plantas industriales")
print(f"\nDistribución por sector:")
print(df['sector'].value_counts())
print(f"\nDistribución por país:")
print(df['pais'].value_counts())
print(f"\nEstadísticas de la huella (tCO2e/año):")
print(df['huella_tCO2e_anual'].describe().round(0))

# Guardar
df.to_csv('huella_carbono_industrial.csv', index=False)
print(f"\n✅ Guardado en: huella_carbono_industrial.csv")
print(f"   Filas: {len(df)} | Columnas: {len(df.columns)}")
