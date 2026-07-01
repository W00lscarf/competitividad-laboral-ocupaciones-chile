# Competitividad Laboral por Ocupación y Sector en Chile 🇨🇱

> *¿Qué ocupaciones y sectores están ganando terreno en el mercado laboral chileno, y cuáles lo están perdiendo? ¿Dónde crece el salario real? ¿Dónde hay más rotación e informalidad?*

Este proyecto usa datos oficiales del **SIMEL-INE** (API SDMX, pública y sin autenticación) para construir un panorama de qué grupos ocupacionales y sectores económicos se vuelven más o menos competitivos en el mercado laboral chileno, combinando participación en el empleo, informalidad, salario real y cesantía.

---

## Alcance y limitación reconocida

Este análisis trabaja a nivel de **grupo ocupacional (CIUO, 9 categorías)** y **sector económico (rama de actividad, 19 categorías)** — no a nivel de **carrera o área de formación específica**. Se investigó explícitamente si la ESI o el catálogo completo de SIMEL (204 datasets revisados) tenían una variable de campo de estudio, y no existe: solo hay nivel educativo (básica/media/técnica/universitaria/posgrado), no disciplina.

**Para análisis de empleabilidad por carrera específica**, la fuente pública correcta en Chile es **[Mi Futuro / SIES](https://www.mifuturo.cl)** (Subsecretaría de Educación Superior, Mineduc), que publica empleabilidad e ingresos por carrera e institución — no se usa en este proyecto.

---

## Datasets utilizados

| Dataset | Qué mide | Cobertura |
|---|---|---|
| `DF_OCUCIUO_CIUO_SEXO` | Ocupados por grupo ocupacional (CIUO-08.cl) | 2017-2026, mensual (trimestre móvil) |
| `DF_OCURAMA_RAMA_SEXO` | Ocupados por sector económico | 2013-2026, mensual (trimestre móvil) |
| `DF_TOI_CIUO_SEXO` | Tasa de ocupación informal por ocupación | 2017-2026, mensual |
| `DF_YRMEDIOOCU_SEXO_CIUO` | Ingreso medio **real** (ya deflactado por el INE) por ocupación | 2017-2024, anual |
| `DF_YRMEDIOOCU_SEXO_RAMA` | Ingreso medio **real** por sector | 2014-2024, anual |
| `DF_NSOLICSC_RAMA` | Solicitudes aprobadas del Seguro de Cesantía por sector | 2019-2025, mensual |
| `DF_TDES_SEXO` | Tasa de desocupación nacional (contexto) | serie larga, mensual |

**Nota de codificación:** estos datasets usan `SEXO == 'AS'` (Ambos Sexos) para el total, a diferencia de otros dataflows SIMEL que usan `'_T'` — cada dataflow SDMX puede tener su propio codelist.

---

## Estructura del proyecto

```
competitividad-laboral-ocupaciones-chile/
├── notebooks/
│   ├── 01_descarga_exploracion.ipynb           ← descarga los 7 datasets SIMEL
│   ├── 02_ocupaciones_empleo_informalidad.ipynb ← ¿qué ocupaciones ganan/pierden participación? + informalidad
│   ├── 03_sectores_empleo_cesantia.ipynb       ← ¿qué sectores ganan/pierden participación? + tasa de cesantía relativa
│   └── 04_salarios_reales_ranking.ipynb        ← crecimiento del salario real + ranking final de competitividad
├── data/            ← CSVs descargados (se regeneran ejecutando el notebook 01)
├── outputs/
│   └── figures/     ← gráficos exportados en PNG
└── requirements.txt
```

---

## Principales hallazgos

**Ocupaciones (2017-2026):**
- **Profesionales** es la ocupación que más gana participación en el empleo (+0.55 pp/año), pasando de 12.8% a 17.5% del total ocupado
- **Ocupaciones elementales** es la que más pierde participación (-0.44 pp/año), de 19.8% a 16.3% — pero paradójicamente su salario real crece con fuerza (+1.8%/año), probablemente por efecto de alzas del salario mínimo
- **Apoyo administrativo** también retrocede fuertemente (-0.24 pp/año), consistente con digitalización de tareas de oficina

**Sectores (2013-2026):**
- **Salud** es el sector que más gana participación (+0.26 pp/año), de 4.6% a 7.9% del empleo
- **Servicios administrativos** y **Construcción** muestran la mayor tasa de cesantía relativa (solicitudes por cada 1.000 ocupados) — señal de mayor rotación/inestabilidad laboral

**Ranking compuesto:** combina crecimiento de empleo y de salario real en un score único (notebook 04) — pero el detalle importa: una ocupación puede rankear alto por ganar en una sola dimensión mientras retrocede en la otra.

---

## Cómo reproducir

```bash
git clone https://github.com/W00lscarf/competitividad-laboral-ocupaciones-chile
cd competitividad-laboral-ocupaciones-chile
pip install -r requirements.txt
jupyter lab
# Ejecutar en orden: 01 → 04 (el notebook 01 descarga todos los datos automáticamente)
```

---

## Stack técnico

**Python 3.11** · pandas · numpy · matplotlib · seaborn · scipy · requests

---

## Licencia

MIT — libre uso con atribución.
