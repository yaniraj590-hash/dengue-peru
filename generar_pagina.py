"""Genera index.html a partir de docs/resultados.json y docs/charts/*.png.
La página solo muestra resultados calculados por src/analisis.py."""
import json
from pathlib import Path
DOCS = Path(__file__).resolve().parent
R = json.load(open(DOCS / "resultados.json", encoding="utf-8"))
n = lambda x: f"{int(round(x)):,}".replace(",", "\u00a0")
d = lambda x, k=1: f"{x:.{k}f}".replace(".", ",")
p = lambda x, k=1: d(x, k) + " %"
N = R["n_inicial"]; py = R["por_ano"]; dep = list(R["top_dep"].items()); se = R["sev_edad"]; ge = R["grupo_edad"]
sem126 = R["trimestres"]["S1-13"] + R["trimestres"]["S14-26"]
kpi = [(n(N), "casos notificados 2000–2025"), (n(py["2024"]), "casos en 2024, el pico"), (p(R["pct_2023_24"]), "del total en solo 2023–2024"), (p(R["pct_top3"]), "en Piura, Lima y Loreto")]
fig = lambda f, t, txt: f'<figure><img src="{f}" alt="{t}"><figcaption><b>{t}</b><br>{txt}</figcaption></figure>'
html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dengue en el Perú, 2000–2025</title>
<style>
:root{{--bg:#fbfaf7;--fg:#1c1f24;--mut:#5b6270;--ac:#1f3b63;--ac2:#d28b26;--card:#fff;--bd:#e4e1d8}}
@media(prefers-color-scheme:dark){{:root{{--bg:#14171c;--fg:#e8e6e1;--mut:#a3a9b5;--ac:#8fb0e0;--ac2:#e3a948;--card:#1c2027;--bd:#2c313b}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:17px/1.65 Georgia,'Times New Roman',serif}}
main{{max-width:820px;margin:0 auto;padding:40px 20px 80px}}
h1{{font-size:2.1rem;line-height:1.2;margin:0 0 .3em;color:var(--ac)}} h2{{margin-top:2.2em;border-bottom:1px solid var(--bd);padding-bottom:.2em}}
.sub{{color:var(--mut)}} .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:24px 0}}
.kpi{{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:14px}} .kpi b{{display:block;font-size:1.6rem;color:var(--ac)}} .kpi span{{font-size:.85rem;color:var(--mut)}}
figure{{margin:1.6em 0;background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:12px}} img{{max-width:100%;height:auto;background:#fff;border-radius:6px}}
figcaption{{font-size:.9rem;color:var(--mut);margin-top:8px}} table{{border-collapse:collapse;width:100%;font-size:.95rem}} th,td{{padding:6px 8px;border-bottom:1px solid var(--bd);text-align:left}} td.r,th.r{{text-align:right}}
footer{{margin-top:3em;font-size:.85rem;color:var(--mut)}} a{{color:var(--ac)}}
</style></head><body><main>
<h1>Dengue en el Perú, 2000–2025</h1>
<p class="sub">¿Cómo ha evolucionado el dengue y en qué departamentos, épocas del año y grupos de edad se concentra la mayor carga? · Trabajo final de Fundamentos de Ciencia de Datos (ISIL, 2026-20) · Darrinzon Andrés Muñoz Leandro</p>
<div class="kpis">{''.join(f'<div class="kpi"><b>{a}</b><span>{b}</span></div>' for a, b in kpi)}</div>

<h2>Pregunta y público</h2>
<p>Está pensado para quienes planifican la respuesta sanitaria (CDC-MINSA y direcciones regionales de salud): ayuda a decidir dónde y cuándo adelantar el control del mosquito y qué grupos priorizar en el triaje.</p>

<h2>Datos y limpieza</h2>
<p>Fuente: datos abiertos de vigilancia epidemiológica de dengue 2000–2025 del <a href="https://www.dge.gob.pe/">CDC-MINSA</a> (acceso público, sin nombres ni documentos de identidad). Todo el procesamiento se hizo con Python y pandas (<code>analisis.py</code>).</p>
<table><tr><th>Paso</th><th class="r">Antes</th><th class="r">Después</th></tr>
<tr><td>Carga del CSV</td><td class="r">—</td><td class="r">{n(N)}</td></tr>
<tr><td>Tipos, texto normalizado y edad unificada en años</td><td class="r">{n(N)}</td><td class="r">{n(N)}</td></tr>
<tr><td>{R['edad_invalida']} edades imposibles (&gt;&nbsp;110 años) pasan a faltante</td><td class="r">{n(N)}</td><td class="r">{n(R['n_final_edad'])} con edad válida</td></tr>
<tr><td>{n(R['duplicados'])} filas duplicadas: se conservan (no hay identificador de caso)</td><td class="r">{n(N)}</td><td class="r">{n(N)}</td></tr></table>

<h2>Resultados</h2>
{fig('fig1.png','Evolución anual', f"El salto de 2023 ({n(py['2023'])}) y 2024 ({n(py['2024'])}) no tiene precedentes: entre 2003 y 2022 el máximo anual fue {n(py['2017'])}. La mediana anual es {n(R['mediana_anual'])} casos.")}
{fig('fig2.png','Concentración territorial', f"Piura ({n(dep[0][1])}), Lima ({n(dep[1][1])}) y Loreto ({n(dep[2][1])}) suman {p(R['pct_top3'])}. En Lima, {p(R['lima_2324']/dep[1][1]*100)} de los casos ocurrió en 2023–2024.")}
{fig('fig3.png','Estacionalidad', f"Las semanas 1 a 26 reúnen {p(sem126)} de los casos; el máximo cae en la semana {R['sem_pico']}. Cada serie usa su propio eje para que 2023–2024 no oculte la forma de los otros años.")}
{fig('fig4.png','Edad y gravedad', f"Los adultos de 30 a 59 años aportan más casos, pero los niños de 5 a 11 años tienen la mayor proporción con signos de alarma o grave ({p(se['5-11']['pct_alarma_grave'])}) y los mayores de 60 años la mayor proporción de dengue grave ({p(se['60 o más']['pct_grave'],2)}).")}

<h2>Limitaciones y ética</h2>
<p>Son casos absolutos, no tasas por población. Los duplicados no pueden distinguirse de casos reales; sin ellos quedarían {n(R['n_sin_dup'])} registros y el pico pasaría de 2024 a 2023, pero Piura, Lima y Loreto seguirían a la cabeza. El año 2025 podría estar incompleto. Aunque no hay nombres ni documentos, edad, sexo y localidad pequeña combinados podrían identificar personas, por eso solo se muestran resultados agregados.</p>
<footer>Código y datos: archivos <code>analisis.py</code> y <code>.csv.gz</code> del repositorio. Los datos originales pertenecen al CDC-MINSA (Perú).</footer>
</main></body></html>"""
(DOCS / "index.html").write_text(html, encoding="utf-8")
print("Listo: index.html")
