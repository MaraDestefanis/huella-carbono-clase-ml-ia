# 📐 Marco conceptual · Huella de Carbono

**Lectura previa a Clase 4 · Programa IA · UM**
*Mgter. Mara Destéfanis*

---

## ¿Qué es la huella de carbono?

La **huella de carbono** mide la cantidad total de **gases de efecto invernadero (GEI)** emitidos directa o indirectamente por una persona, producto, organización o evento, expresada en una unidad común: **toneladas de CO₂ equivalente (tCO₂e)**.

El "equivalente" es clave: hay varios gases (metano, óxido nitroso, refrigerantes, etc.) y todos se convierten a CO₂ usando su **GWP** (Global Warming Potential).

| Gas | GWP a 100 años |
|---|---|
| CO₂ | 1 |
| Metano (CH₄) | 28 |
| Óxido nitroso (N₂O) | 265 |
| Refrigerantes (HFC, SF₆) | 1,000 — 23,500 |

Por eso 1 kg de metano equivale a 28 kg de CO₂e.

---

## Los 3 alcances · GHG Protocol

Es el estándar mundial de medición. Cualquier reporte serio (CDP, ISO 14064, GRI, SBTi) los usa.

| Scope | Qué incluye | Ejemplos |
|---|---|---|
| **Scope 1** · Directas | Combustión propia, vehículos propios, fugas | Gas natural en planta, flota propia, refrigerantes |
| **Scope 2** · Indirectas energía | Electricidad, vapor, calor comprados | Factura eléctrica de oficinas y plantas |
| **Scope 3** · Otras indirectas | Cadena de valor: proveedores, viajes, residuos | Insumos comprados, fletes tercerizados, viajes laborales, uso del producto vendido |

> 💡 **Dato pedagógico clave:** Scope 3 suele ser el **70-90% del total** de una empresa, y es el más difícil de medir. Acá es donde el ML aporta más valor real.

---

## ¿Cómo se calcula tradicionalmente?

La fórmula base es engañosamente simple:

> **Emisiones = Dato de actividad × Factor de emisión**

**Ejemplo concreto:**
- Dato de actividad: 1.000 kWh consumidos
- Factor de emisión (Argentina 2023): 0,367 kgCO₂e/kWh
- Emisiones: 1.000 × 0,367 = **367 kgCO₂e**

**El problema:**
- Los **factores de emisión** vienen de bases de datos (Ecoinvent, DEFRA, IPCC, factores nacionales)
- Cambian por país, por año, por tecnología
- En Scope 3 hay que pedir a cada proveedor su huella, lo cual rara vez ocurre

---

## ¿Por qué Machine Learning aporta valor?

Tres motivos concretos:

1. **Estimación cuando faltan datos** — un proveedor no reporta su huella → modelo predice basándose en sector, tamaño, geografía
2. **Predicción a futuro** — ¿cuánto emitirá la planta el próximo trimestre con esta producción y mix energético?
3. **Análisis contrafáctico** — ¿qué pasa si reemplazo el 30% del consumo eléctrico por solar? Esto requiere un modelo, no una tabla.

---

## Datasets públicos para profundizar

- **Our World in Data · CO2 emissions** → https://github.com/owid/co2-data
- **EDGAR (UE)** · Emisiones por país y sector → https://edgar.jrc.ec.europa.eu/
- **IPCC Emission Factor Database** → https://www.ipcc-nggip.iges.or.jp/EFDB/main.php
- **CDP Disclosure** · reportes empresa por empresa → https://www.cdp.net/en/data
- **DEFRA UK GHG Conversion Factors** · factores oficiales 2024

---

## Métricas que importan en el modelo

Para predicciones de huella, las métricas estándar (MAE, RMSE, R², MAPE) sirven, pero **agregamos métricas de dominio**:

- **Error en tCO₂e absolutas** → útil para reportar al negocio
- **Error porcentual vs. inventario verificado** → los estándares de auditoría aceptan ±5% de margen para certificación; >10% no certifica

> 🔑 **La métrica importa según la pregunta de negocio:**
> - Para reportar a CDP → MAPE bajo
> - Para detectar outliers en auditoría → R² alto
> - No hay "mejor modelo absoluto"

---

## Qué vamos a hacer en clase

1. Generar predicciones con un dataset sintético de 800 plantas industriales LATAM
2. Comparar 3 modelos: Regresión Lineal · Ridge · Random Forest
3. Discutir trade-offs y feature importance
4. Empaquetar el mejor modelo en una app Streamlit
