# ============================================
# Análisis Avanzado - Copa del Mundo FIFA 2022
# Comparación de modelos: Regresión Lineal, Árbol de Decisión, Random Forest
# Features: goles históricos, fase del torneo
# Visualización tipo dashboard
# Autor: Alfredo Geovanni Pérez Reyes
# ============================================

import pandas as pd
import matplotlib.pyplot as plt
try:
    import seaborn as sns
    _HAS_SEABORN = True
except Exception:
    sns = None
    _HAS_SEABORN = False
import os
import argparse
import unicodedata


# Utility: ensure plots directory exists and function to save figures
PLOTS_DIR = os.path.join(os.path.dirname(__file__), 'plots')
os.makedirs(PLOTS_DIR, exist_ok=True)

def save_figure(fig_name):
    """Save current matplotlib figure to the plots directory with a timestamped name."""
    path = os.path.join(PLOTS_DIR, fig_name)
    try:
        plt.tight_layout()
        plt.savefig(path, dpi=150)
    except Exception:
        pass
    return path

def safe_filename(s: str) -> str:
    # remove or replace characters not safe for filenames
    keep = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-"
    return ''.join(c if c in keep else '_' for c in s)
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score

# -----------------------------
# 1. Cargar dataset
# -----------------------------
def extraer_gol_regular(valor):
    """Extrae el primer número entero encontrado en el campo de goles.
    Devuelve 0 si no se puede parsear.
    """
    try:
        return int(str(valor).split()[0].split(',')[0])
    except Exception:
        return 0


df = pd.read_csv("data/WorldCupMatches.csv")

# Verificar columnas necesarias
required_columns = ['goles_equipo_a', 'goles_equipo_b', 'fecha_partido', 'fase', 'equipo_a', 'equipo_b']
missing_cols = [col for col in required_columns if col not in df.columns]
if missing_cols:
    raise ValueError(f"Faltan las siguientes columnas en el CSV: {missing_cols}")

# -----------------------------
# 2. Limpiar goles
# -----------------------------
# Limpiar goles
df['goles_equipo_a'] = df['goles_equipo_a'].apply(extraer_gol_regular)
df['goles_equipo_b'] = df['goles_equipo_b'].apply(extraer_gol_regular)

# Asegurar que los valores sean numéricos
df['goles_equipo_a'] = pd.to_numeric(df['goles_equipo_a'], errors='coerce').fillna(0).astype(int)
df['goles_equipo_b'] = pd.to_numeric(df['goles_equipo_b'], errors='coerce').fillna(0).astype(int)
df['fecha_partido'] = pd.to_datetime(df['fecha_partido'], format='%d-%m-%Y', errors='coerce')

# -----------------------------
# 3. Convertir fecha
# -----------------------------
df['fecha_partido'] = pd.to_datetime(df['fecha_partido'], format='%d-%m-%Y', errors='coerce')

# -----------------------------
# 4. Features adicionales
# -----------------------------
# Codificar fase del torneo como numérico
fase_mapping = {
    'Fecha 1': 1, 'Fecha 2': 2, 'Fecha 3': 3,
    'Octavos de final': 4, 'Cuartos de final': 5,
    'Semifinales': 6, 'Tercer puesto': 7, 'Final': 8
}
df['fase_num'] = df['fase'].map(fase_mapping).fillna(0).astype(int)

# Promedio de goles históricos por equipo en el dataset
avg_goals_a = df.groupby('equipo_a')['goles_equipo_a'].transform('mean')
avg_goals_b = df.groupby('equipo_b')['goles_equipo_b'].transform('mean')
df['avg_goles_a'] = avg_goals_a
df['avg_goles_b'] = avg_goals_b

# -----------------------------
# 5. Variables para ML
# -----------------------------
features = ['goles_equipo_a', 'fase_num', 'avg_goles_a', 'avg_goles_b']
X = df[features]
y = df['goles_equipo_b']

# División entrenamiento/prueba
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# -----------------------------
# 6. Definir modelos
# -----------------------------
models = {
    "Regresión Lineal": LinearRegression(),
    "Árbol de Decisión": DecisionTreeRegressor(random_state=42),
    "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42)
}

# --- CLI: selección de modelos a ejecutar/plotear
def _normalize(text: str) -> str:
    # remove accents and lowercase for fuzzy matching
    if not isinstance(text, str):
        return ''
    nfkd = unicodedata.normalize('NFKD', text)
    return ''.join([c for c in nfkd if not unicodedata.combining(c)]).lower()

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--models', type=str, default=None,
                    help='Comma-separated model names to run/plot (e.g. "Regresión Lineal,Random Forest").')
parser.add_argument('--open-report', action='store_true', help='Abrir el report HTML al finalizar (Windows).')
args, _ = parser.parse_known_args()

selected_models = None
if args.models:
    requested = [s.strip() for s in args.models.split(',') if s.strip()]
    requested_norm = [_normalize(s) for s in requested]
    # filter models by fuzzy containment of normalized names
    selected_models = {name: m for name, m in models.items()
                       if any(req in _normalize(name) for req in requested_norm)}
    if not selected_models:
        print(f"No se reconocieron modelos en --models={args.models}. Se usarán todos los modelos.")
        selected_models = models

        # Predicciones de ejemplo (se usan dentro del loop de modelos)
        nuevos_partidos = pd.DataFrame({
            'goles_equipo_a': [1, 2],
            'fase_num': [4, 4],  # Octavos de final
            'avg_goles_a': [1.5, 2.0],
            'avg_goles_b': [1.2, 0.8]
        })
else:
    selected_models = models

# -----------------------------
# 7. Entrenamiento, predicción y evaluación
# -----------------------------
results = {}

for name, model in selected_models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    results[name] = {"MSE": mse, "R2": r2}

    print(f"\n{name}:")
    print(" - MSE:", round(mse, 2))
    print(" - R²:", round(r2, 2))

    # Gráfica comparativa
    # Figura 1: Real vs Predicción
    try:
        plt.figure(figsize=(8, 5))
        if _HAS_SEABORN:
            sns.scatterplot(x=y_test, y=y_pred, alpha=0.7)
        else:
            plt.scatter(y_test, y_pred, alpha=0.7)
        plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--')
        plt.xlabel("Goles reales equipo B")
        plt.ylabel("Goles predichos equipo B")
        plt.title(f"{name} - Real vs Predicción")
        # annotation: MSE and R2
        ann = f"MSE: {mse:.2f}\nR²: {r2:.2f}"
        plt.gca().text(0.02, 0.98, ann, transform=plt.gca().transAxes,
                       fontsize=10, va='top', bbox=dict(boxstyle='round', fc='w', alpha=0.8))
        fname = safe_filename(f"{name}_MSE_{mse:.4f}_R2_{r2:.4f}_real_vs_pred.png")
        save_figure(fname)
        plt.close()
    except Exception:
        pass

    # Figura 2: Residuos (histograma)
    try:
        residuals = y_test - y_pred
        plt.figure(figsize=(8, 4))
        if _HAS_SEABORN:
            sns.histplot(residuals, kde=True)
        else:
            plt.hist(residuals, bins=10, alpha=0.7)
        plt.xlabel('Residual (real - pred)')
        plt.title(f"{name} - Residuos")
        # annotation: residual stats
        mean_res = float(residuals.mean())
        std_res = float(residuals.std())
        ann2 = f"mean: {mean_res:.2f}\nstd: {std_res:.2f}"
        plt.gca().text(0.98, 0.98, ann2, transform=plt.gca().transAxes,
                       fontsize=9, va='top', ha='right', bbox=dict(boxstyle='round', fc='w', alpha=0.8))
        fname2 = safe_filename(f"{name}_MSE_{mse:.4f}_R2_{r2:.4f}_residuals.png")
        save_figure(fname2)
        plt.close()
    except Exception:
        pass

    # Figura 3: Predicciones para nuevos partidos
    try:
        preds = model.predict(nuevos_partidos)
        plt.figure(figsize=(6, 3))
        x = range(len(preds))
        plt.bar(x, preds, alpha=0.8)
        plt.xticks(x, [f"Partido_{i+1}" for i in x])
        plt.ylabel('Goles predichos equipo B')
        plt.title(f"{name} - Predicciones nuevos partidos")
        # annotation: show predicted values on bars
        for xi, pv in zip(x, preds):
            plt.text(xi, pv + 0.02, f"{pv:.2f}", ha='center', va='bottom', fontsize=9)
        fname3 = safe_filename(f"{name}_MSE_{mse:.4f}_R2_{r2:.4f}_new_preds.png")
        save_figure(fname3)
        plt.close()
    except Exception:
        pass

# -----------------------------
# 8. Comparación resumida
# -----------------------------
results_df = pd.DataFrame(results).T
print("\nComparación de modelos:")
print(results_df)

# Guardar métricas a CSV en la carpeta de plots
try:
    csv_path = os.path.join(PLOTS_DIR, 'model_comparison.csv')
    results_df.to_csv(csv_path, float_format='%.4f')
    print(f"Métricas guardadas en: {csv_path}")
except Exception:
    pass

# -----------------------------
# Resumen por selección (equipos)
# -----------------------------
try:
    # Agregados por equipo cuando juega como equipo_a
    a_stats = df.groupby('equipo_a').agg(
        matches_a=('equipo_a', 'count'),
        goals_a_for=('goles_equipo_a', 'sum'),
        goals_a_against=('goles_equipo_b', 'sum')
    ).rename_axis('team')

    # Agregados por equipo cuando juega como equipo_b
    b_stats = df.groupby('equipo_b').agg(
        matches_b=('equipo_b', 'count'),
        goals_b_for=('goles_equipo_b', 'sum'),
        goals_b_against=('goles_equipo_a', 'sum')
    ).rename_axis('team')

    team_summary = a_stats.join(b_stats, how='outer').fillna(0)
    team_summary['matches_played'] = team_summary['matches_a'] + team_summary['matches_b']
    team_summary['goals_for'] = team_summary['goals_a_for'] + team_summary['goals_b_for']
    team_summary['goals_against'] = team_summary['goals_a_against'] + team_summary['goals_b_against']
    team_summary['goal_diff'] = team_summary['goals_for'] - team_summary['goals_against']
    team_summary['avg_goals_for'] = team_summary['goals_for'] / team_summary['matches_played'].replace(0, 1)

    team_summary = team_summary.reset_index()[['team', 'matches_played', 'goals_for', 'goals_against', 'goal_diff', 'avg_goals_for']]

    team_csv = os.path.join(PLOTS_DIR, 'team_summary.csv')
    team_summary.to_csv(team_csv, index=False, float_format='%.4f')
    print(f"Resumen por selección guardado en: {team_csv}")

    # Gráfico: goals for por selección
    try:
        plt.figure(figsize=(10, 6))
        plot_df = team_summary.sort_values('goals_for', ascending=False)
        plt.bar(plot_df['team'], plot_df['goals_for'], color='tab:blue')
        plt.xticks(rotation=45, ha='right')
        plt.ylabel('Goles a favor')
        plt.title('Goles a favor por selección')
        plt.tight_layout()
        team_plot = os.path.join(PLOTS_DIR, 'team_goals.png')
        plt.savefig(team_plot, dpi=150)
        plt.close()
    except Exception:
        pass
except Exception as e:
    print('No se pudo generar resumen por selección:', e)

# -----------------------------
# Resumen por jugador (top goleadores)
# -----------------------------
try:
    import re
    from collections import Counter
    from difflib import get_close_matches

    def extract_scorers_cell(cell):
        """Extrae una lista de nombres desde el campo de goleadores del CSV."""
        if pd.isna(cell):
            return []
        s = str(cell)
        parts = [p.strip() for p in s.split(';') if p.strip()]
        names = []
        for p in parts:
            # limpiar comas y espacios
            p = p.strip().strip(',')
            # eliminar prefijo de minuto como 16' o 90(+1)'
            if "'" in p:
                p = p.split("'", 1)[1].strip()
            # eliminar anotaciones entre paréntesis
            p = re.sub(r"\(.*?\)", "", p).strip()
            # si queda vacío, skip
            if not p:
                continue
            # algunos tokens traen prefijos residuales, tomar la porción alfanumérica final
            p = p.strip().strip(',')
            names.append(p)
        return names

    # Normalización de nombres: quitar tildes, puntos, espacios extra y normalizar mayúsculas
    def normalize_name(name: str) -> str:
        if not name:
            return ''
        # quitar espacios extremos y puntos de iniciales
        name = name.strip().replace('.', '')
        # eliminar múltiples espacios
        name = re.sub(r"\s+", " ", name)
        # quitar tildes
        name = ''.join(c for c in unicodedata.normalize('NFKD', name) if not unicodedata.combining(c))
        return name.title()

    def deduplicate_names(names_list, cutoff=0.85):
        # Consolidate similar names using get_close_matches
        canonical = []
        for n in names_list:
            if not n:
                continue
            best = None
            for c in canonical:
                # use simple lowercase comparison with get_close_matches on a small list
                matches = get_close_matches(n.lower(), [c.lower()], n=1, cutoff=cutoff)
                if matches:
                    best = c
                    break
            if best:
                # replace n with canonical best
                continue
            else:
                canonical.append(n)
        # Return a mapping for replacements
        mapping = {}
        for n in names_list:
            if not n:
                continue
            found = None
            for c in canonical:
                matches = get_close_matches(n.lower(), [c.lower()], n=1, cutoff=cutoff)
                if matches:
                    found = c
                    break
            mapping[n] = found if found else n
        return mapping

    player_counter = Counter()
    player_team = {}

    raw_names = []
    rows_to_add = []
    for _, row in df.iterrows():
        team_a = row.get('equipo_a')
        team_b = row.get('equipo_b')
        names_a = [normalize_name(n) for n in extract_scorers_cell(row.get('goleadores_equipo_a', ''))]
        names_b = [normalize_name(n) for n in extract_scorers_cell(row.get('goleadores_equipo_b', ''))]
        raw_names.extend(names_a)
        raw_names.extend(names_b)
        rows_to_add.append((team_a, names_a))
        rows_to_add.append((team_b, names_b))

    # Build dedup mapping from observed raw names
    dedup_map = deduplicate_names([n for n in raw_names if n])

    for team, names in rows_to_add:
        for name in names:
            if not name:
                continue
            canon = dedup_map.get(name, name)
            player_counter[canon] += 1
            if canon not in player_team:
                player_team[canon] = team

    players_summary = pd.DataFrame([
        {'player': p, 'team': player_team.get(p, ''), 'goals': c}
        for p, c in player_counter.items()
    ])
    players_summary = players_summary.sort_values('goals', ascending=False).reset_index(drop=True)

    player_csv = os.path.join(PLOTS_DIR, 'player_summary.csv')
    players_summary.to_csv(player_csv, index=False)
    print(f"Resumen por jugador guardado en: {player_csv}")

    # Top scorers plot (top 20)
    try:
        topn = players_summary.head(20)
        plt.figure(figsize=(10, 6))
        plt.barh(topn['player'][::-1], topn['goals'][::-1], color='tab:green')
        plt.xlabel('Goles')
        plt.title('Top goleadores (total)')
        plt.tight_layout()
        player_plot = os.path.join(PLOTS_DIR, 'player_top_scorers.png')
        plt.savefig(player_plot, dpi=150)
        plt.close()
    except Exception:
        pass
except Exception as e:
    print('No se pudo generar resumen por jugador:', e)
# Generar un HTML simple que muestre la tabla y las imágenes existentes
try:
    html_path = os.path.join(PLOTS_DIR, 'report.html')
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write('<!doctype html>\n<html><head><meta charset="utf-8"><title>Report - Model Comparison</title>')
        f.write('<style>body{font-family:Arial,Helvetica,sans-serif;margin:20px;} .grid{display:flex;flex-wrap:wrap;gap:12px;} .thumb{width:240px;border:1px solid #ccc;padding:6px;background:#fff} img{max-width:100%;height:auto;display:block;} table{border-collapse:collapse;margin-top:8px} table, th, td{border:1px solid #ddd;padding:6px}</style>')
        f.write('</head><body>\n')
        f.write('<h1>Comparación de modelos</h1>\n')
        f.write(results_df.to_html(classes="table table-striped", float_format='%.4f'))
        # incluir resumen por selección si existe
        team_csv_local = os.path.join(PLOTS_DIR, 'team_summary.csv')
        team_plot_local = os.path.join(PLOTS_DIR, 'team_goals.png')
        if os.path.exists(team_csv_local):
            try:
                team_df = pd.read_csv(team_csv_local)
                f.write('<h2>Resumen por selección</h2>\n')
                f.write(team_df.to_html(index=False, float_format='%.4f'))
            except Exception:
                pass
        if os.path.exists(team_plot_local):
            f.write('<h3>Goles a favor por selección</h3>')
            f.write(f'<img src="{os.path.basename(team_plot_local)}" style="max-width:900px; height:auto; border:1px solid #ccc;"/>')
        # incluir resumen por jugador si existe
        player_csv_local = os.path.join(PLOTS_DIR, 'player_summary.csv')
        player_plot_local = os.path.join(PLOTS_DIR, 'player_top_scorers.png')
        if os.path.exists(player_csv_local):
            try:
                p_df = pd.read_csv(player_csv_local)
                f.write('<h2>Top goleadores</h2>\n')
                f.write(p_df.head(20).to_html(index=False))
            except Exception:
                pass
        if os.path.exists(player_plot_local):
            f.write('<h3>Top goleadores - gráfico</h3>')
            f.write(f'<img src="{os.path.basename(player_plot_local)}" style="max-width:900px; height:auto; border:1px solid #ccc;"/>')
        f.write('<h2>Gráficas</h2>\n')
        f.write('<div class="grid">')
        # List PNGs in plots dir and include thumbnails that link to full images
        for fn in sorted(os.listdir(PLOTS_DIR)):
            if fn.lower().endswith('.png'):
                f.write('<div class="thumb">')
                f.write(f'<a href="{fn}" target="_blank"><img src="{fn}"/></a>')
                f.write(f'<div style="font-size:12px;margin-top:6px;word-break:break-all">{fn}</div>')
                f.write('</div>')
        f.write('</div>\n')
        f.write('</body></html>')
    print(f"HTML report generado en: {html_path}")
except Exception as e:
    print('No se pudo generar el HTML report:', e)

# Abrir report si se pidió
try:
    if getattr(args, 'open_report', False):
        if os.name == 'nt':
            os.startfile(html_path)
        else:
            print('Open report is only implemented for Windows via --open-report')
except Exception:
    pass

# -----------------------------
# 9. Predicción de nuevos partidos (ejemplo)
# -----------------------------
print("\nPredicciones de goles visitantes para nuevos partidos (ejemplo):")
# -----------------------------
# Fin del script
# -----------------------------

if __name__ == '__main__':
    # already executed as script top-to-bottom; nothing to do here.
    pass
# -----------------------------
# Fin del script
# -----------------------------
