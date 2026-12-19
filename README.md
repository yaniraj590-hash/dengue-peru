# Dengue en el Perú, 2000–2025

Trabajo final de **Fundamentos de Ciencia de Datos** (ISIL, 2026-20) · Darrinzon Andrés Muñoz Leandro.

**Pregunta:** ¿cómo ha evolucionado el dengue entre 2000 y 2025 y en qué departamentos, épocas del año y grupos de edad se concentra la mayor carga de casos y de formas graves?

## Datos
- Fuente: datos abiertos de vigilancia epidemiológica de dengue 2000–2025, CDC-MINSA (Perú), https://www.dge.gob.pe/
- 1 065 274 registros, 15 variables. No contiene nombres ni documentos de identidad.
- Se incluye comprimido en este repositorio (el original pesa ~118 MB y supera el límite de GitHub; pandas lee el `.csv.gz` directamente).

## Archivos
- `analisis.py`: limpieza, estadísticas y gráficos (genera `resultados.json` y `fig1-4.png`)
- `generar_pagina.py`: genera `index.html` solo con esos resultados
- `index.html`: página con los resultados
- `datos_abiertos_vigilancia_dengue_2000_2025_0.csv.gz`: datos originales comprimidos

## Cómo reproducir
```bash
pip install -r requirements.txt
python analisis.py
python generar_pagina.py
```

## Herramientas
Python 3, pandas, numpy, matplotlib; asistencia de IA (Claude) para generar y revisar el código.

## Limpieza (resumen)
Tipos y texto normalizados; edad unificada en años; 14 edades imposibles pasadas a faltante; 149 433 duplicados exactos conservados (no hay identificador de caso). Base final: 1 065 274 registros.
