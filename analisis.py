"""Autor: Darrinzon Andrés Muñoz Leandro. Análisis de la vigilancia epidemiológica del dengue en el Perú, 2000-2025."""
import json
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from pathlib import Path
RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv.gz"
SALIDA = RAIZ
FUENTE = "Fuente: CDC-MINSA, datos abiertos de vigilancia de dengue 2000-2025. Elaboración propia."

def guardar(fig, ax, titulo, nombre):
    ax.set_title(titulo, fontsize=10, fontweight="bold", loc="left")
    fig.text(0.01, 0.01, FUENTE, fontsize=7, color="#555")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(SALIDA / nombre, dpi=200)
    plt.close(fig)

plt.rcParams.update({"font.family": "Liberation Serif", "font.size": 10})
miles = FuncFormatter(lambda x, p: f"{int(x):,}".replace(",", " "))
R = {}

# 1. Carga y limpieza ---------------------------------------------------------
df = pd.read_csv(RUTA, dtype=str)  # pandas lee directamente el .csv.gz
R["n_inicial"] = len(df)
R["faltantes"] = df.isna().sum().to_dict()
R["duplicados"] = int(df.duplicated().sum())
for c in ["departamento", "provincia", "distrito", "enfermedad", "sexo", "tipo_dx"]:
    df[c] = df[c].str.strip().str.upper()
df["ano"] = df["ano"].astype(int); df["semana"] = df["semana"].astype(int)
df["edad"] = pd.to_numeric(df["edad"], errors="coerce")
df["edad_anios"] = np.select([df.tipo_edad == "A", df.tipo_edad == "M", df.tipo_edad == "D"],
                             [df.edad, df.edad / 12, df.edad / 365], np.nan)
R["edad_invalida"] = int((df.edad_anios > 110).sum())
df.loc[df.edad_anios > 110, "edad_anios"] = np.nan
df["gravedad"] = df.enfermedad.map({"DENGUE SIN SIGNOS DE ALARMA": "Sin signos de alarma",
    "DENGUE CON SIGNOS DE ALARMA": "Con signos de alarma", "DENGUE GRAVE": "Grave"})
df["grupo_edad"] = pd.cut(df.edad_anios, [-0.01, 4, 11, 17, 29, 59, 200],
    labels=["0-4", "5-11", "12-17", "18-29", "30-59", "60 o más"])
R["n_final_edad"] = int(df.edad_anios.notna().sum())
R["n_sin_dup"] = int(len(df.drop_duplicates()))
R["n_total_final"] = len(df)
R["confirmados"] = int((df.tipo_dx == "C").sum()); R["probables"] = int((df.tipo_dx == "P").sum())
R["sexo"] = df.sexo.value_counts().to_dict()
R["gravedad"] = df.gravedad.value_counts().to_dict()
R["max_sem_2025"] = int(df[df.ano == 2025].semana.max())

# 2. Estadísticas -------------------------------------------------------------
por_ano = df.groupby("ano").size()
R["por_ano"] = por_ano.to_dict()
R["media_anual"] = float(por_ano.mean()); R["mediana_anual"] = float(por_ano.median())
R["desv_anual"] = float(por_ano.std())
R["pico_ano"] = int(por_ano.idxmax()); R["pico_n"] = int(por_ano.max())
R["pct_2023_24"] = float(por_ano[[2023, 2024]].sum() / len(df) * 100)
R["n_2023_24"] = int(por_ano[[2023, 2024]].sum())
dep = df.departamento.value_counts()
R["top_dep"] = dep.head(10).to_dict(); R["n_dep"] = int(dep.size)
R["pct_top3"] = float(dep.head(3).sum() / len(df) * 100)
R["pct_top5"] = float(dep.head(5).sum() / len(df) * 100)
ed = df.edad_anios.dropna()
R["edad"] = {"media": ed.mean(), "mediana": ed.median(), "desv": ed.std(), "q1": ed.quantile(.25), "q3": ed.quantile(.75)}
ge = df.grupo_edad.value_counts().sort_index(); R["grupo_edad"] = ge.to_dict()
sev = pd.crosstab(df.grupo_edad, df.gravedad)
sev["pct_alarma_grave"] = (sev["Con signos de alarma"] + sev["Grave"]) / sev.sum(axis=1) * 100
sev["pct_grave"] = sev["Grave"] / sev[["Sin signos de alarma","Con signos de alarma","Grave"]].sum(axis=1) * 100
R["sev_edad"] = sev.round(2).to_dict("index")
sem = df.groupby("semana").size(); R["sem_pico"] = int(sem.idxmax()); R["sem_pico_n"] = int(sem.max())
sem_s = df[~df.ano.isin([2023, 2024])].groupby("semana").size(); R["sem_pico_sin2324"] = int(sem_s.idxmax())
trim = df.assign(t=pd.cut(df.semana, [0, 13, 26, 39, 53], labels=["S1-13", "S14-26", "S27-39", "S40-53"])).t.value_counts(normalize=True).sort_index() * 100
R["trimestres"] = trim.round(1).to_dict()
dd = df.drop_duplicates()
R["top_dep_sin_dup"] = dd.departamento.value_counts().head(5).to_dict()
R["pico_sin_dup"] = int(dd.groupby("ano").size().idxmax())
dep_ano = df[df.ano.isin([2023, 2024])].departamento.value_counts()
R["top_dep_2324"] = dep_ano.head(5).to_dict()
R["piura_pct"] = float(dep["PIURA"] / len(df) * 100)
R["lima_2324"] = int(dep_ano.get("LIMA", 0))
# hombres vs mujeres
R["pct_f"] = float(R["sexo"]["F"] / len(df) * 100)
# gravedad por año (2023-24 vs resto)
R["pct_alarma_grave_total"] = float((df.gravedad != "Sin signos de alarma").mean() * 100)

# 3. Gráficos -----------------------------------------------------------------
AZ, NA, RJ, GR = "#1f3b63", "#d28b26", "#9b2c2c", "#4a4a4a"
fig, ax = plt.subplots(figsize=(6.4, 2.35))
t = pd.crosstab(df.ano, df.gravedad)[["Sin signos de alarma", "Con signos de alarma", "Grave"]]
t.plot(kind="bar", stacked=True, ax=ax, color=[AZ, NA, RJ], width=.8)
ax.set_xlabel("Año epidemiológico"); ax.set_ylabel("Casos notificados")
ax.yaxis.set_major_formatter(miles); ax.legend(frameon=False, fontsize=8, title=None)
ax.spines[["top", "right"]].set_visible(False); plt.xticks(rotation=60, fontsize=8)
guardar(fig, ax, "Casos de dengue notificados por año y gravedad, Perú 2000-2025", "fig1.png")

fig, ax = plt.subplots(figsize=(6.4, 2.5))
d10 = dep.head(10)[::-1]
ax.barh(d10.index.str.title(), d10.values, color=AZ)
for i, v in enumerate(d10.values): ax.text(v + 2500, i, f"{v:,}".replace(",", " "), va="center", fontsize=8)
ax.set_xlabel("Casos notificados, 2000-2025"); ax.xaxis.set_major_formatter(miles)
ax.set_xlim(0, d10.max() * 1.13); ax.spines[["top", "right"]].set_visible(False)
guardar(fig, ax, "Diez departamentos con más casos de dengue, Perú 2000-2025", "fig2.png")

fig, ax = plt.subplots(figsize=(6.4, 2.7))
a = df[df.ano.isin([2023, 2024])].groupby("semana").size() / 2
b = df[~df.ano.isin([2023, 2024])].groupby("semana").size() / 24
ax.plot(a.index, a.values, color=RJ, lw=1.8, label="Promedio anual 2023-2024")
ax2 = ax.twinx(); ax2.plot(b.index, b.values, color=AZ, lw=1.8, label="Promedio anual otros años (2000-2022 y 2025)")
ax.set_xlabel("Semana epidemiológica"); ax.set_ylabel("Casos (2023-2024)", color=RJ); ax2.set_ylabel("Casos (otros años)", color=AZ)
ax.yaxis.set_major_formatter(miles); ax2.yaxis.set_major_formatter(miles)
ax.spines[["top"]].set_visible(False); ax2.spines[["top"]].set_visible(False)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=2)
guardar(fig, ax, "Casos por semana epidemiológica: 2023-2024 frente a los demás años", "fig3.png")

fig, ax = plt.subplots(figsize=(6.4, 2.2))
ax.bar(sev.index.astype(str), sev.pct_alarma_grave, color=NA)
for i, v in enumerate(sev.pct_alarma_grave): ax.text(i, v + .4, f"{v:.1f}".replace(".", ",") + " %", ha="center", fontsize=8)
ax.set_xlabel("Grupo de edad (años)"); ax.set_ylabel("% con signos de alarma o grave")
ax.set_ylim(0, sev.pct_alarma_grave.max() * 1.2); ax.spines[["top", "right"]].set_visible(False)
guardar(fig, ax, "% de casos con signos de alarma o grave según grupo de edad", "fig4.png")

json.dump(R, open(SALIDA / "resultados.json", "w"), ensure_ascii=False, indent=1, default=float)
print("Listo: resultados en resultados.json y gráficos fig1-4.png")
